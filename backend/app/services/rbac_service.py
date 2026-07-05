from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.permissions import ROLE_PERMISSIONS, PermissionCode, RoleName
from app.models.role import Permission, Role, role_permissions
from app.models.user import User
from app.repositories.base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Role)

    async def get_by_name(self, name: str) -> Role | None:
        result = await self._session.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.name == name, Role.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Role]:
        result = await self._session.execute(
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.deleted_at.is_(None))
        )
        return list(result.scalars().all())


class PermissionRepository(BaseRepository[Permission]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Permission)

    async def get_by_code(self, code: str) -> Permission | None:
        result = await self._session.execute(
            select(Permission).where(Permission.code == code)
        )
        return result.scalar_one_or_none()


class RBACService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._roles = RoleRepository(session)
        self._permissions = PermissionRepository(session)

    async def _set_role_permissions(
        self, role: Role, perm_codes: set[PermissionCode], perm_map: dict[str, Permission]
    ) -> None:
        await self._session.execute(
            delete(role_permissions).where(role_permissions.c.role_id == role.id)
        )
        if perm_codes:
            await self._session.execute(
                insert(role_permissions),
                [
                    {"role_id": role.id, "permission_id": perm_map[code.value].id}
                    for code in perm_codes
                ],
            )

    async def seed_roles_and_permissions(self) -> None:
        for code in PermissionCode:
            existing = await self._permissions.get_by_code(code.value)
            if existing is None:
                self._session.add(
                    Permission(code=code.value, description=code.value.replace(":", " "))
                )
        await self._session.flush()

        perm_map: dict[str, Permission] = {}
        result = await self._session.execute(select(Permission))
        for perm in result.scalars().all():
            perm_map[perm.code] = perm

        for role_name, perm_codes in ROLE_PERMISSIONS.items():
            role = await self._roles.get_by_name(role_name.value)
            if role is None:
                role = Role(
                    name=role_name.value,
                    description=f"{role_name.value.replace('_', ' ').title()} role",
                )
                self._session.add(role)
                await self._session.flush()

            await self._set_role_permissions(role, perm_codes, perm_map)

        await self._session.flush()

    async def assign_role(self, user: User, role_name: RoleName) -> User:
        role = await self._roles.get_by_name(role_name.value)
        if role is None:
            raise ValueError(f"Role {role_name.value} not found")

        from sqlalchemy import insert as sql_insert

        from app.models.role import user_roles

        exists = await self._session.execute(
            select(user_roles.c.user_id).where(
                user_roles.c.user_id == user.id,
                user_roles.c.role_id == role.id,
            )
        )
        if exists.first() is None:
            await self._session.execute(
                sql_insert(user_roles).values(user_id=user.id, role_id=role.id)
            )
            await self._session.flush()
        return user

    async def get_user_with_roles(self, user_id: int) -> User | None:
        result = await self._session.execute(
            select(User)
            .options(selectinload(User.roles).selectinload(Role.permissions))
            .where(User.id == user_id, User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()
