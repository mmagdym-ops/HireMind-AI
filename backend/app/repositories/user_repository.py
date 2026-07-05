from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.repositories.base import BaseRepository
from app.schemas.pagination import PaginationParams


class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(
            self._base_query().where(User.email == email.lower())
        )
        return result.scalar_one_or_none()

    async def get_with_roles(self, user_id: int) -> User | None:
        result = await self._session.execute(
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == user_id, User.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        email: str,
        hashed_password: str,
        full_name: str | None = None,
    ) -> User:
        user = User(
            email=email.lower(),
            hashed_password=hashed_password,
            full_name=full_name,
        )
        self._session.add(user)
        await self._session.flush()
        await self._session.refresh(user)
        return user

    async def list_paginated(self, params: PaginationParams) -> tuple[list[User], int]:
        query = self._base_query()
        query = self._apply_search(
            query, params.search, [User.email, User.full_name]  # type: ignore[list-item]
        )
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"email": User.email, "full_name": User.full_name, "created_at": User.created_at},
            User.created_at,
        )
        return await self.paginate(params, query)
