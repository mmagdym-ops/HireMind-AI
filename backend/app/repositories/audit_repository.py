from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditLog
from app.repositories.base import BaseRepository
from app.schemas.pagination import PaginationParams


class AuditRepository(BaseRepository[AuditLog]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, AuditLog)

    async def create(
        self,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        user_id: int | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        details: str | None = None,
    ) -> AuditLog:
        log = AuditLog(
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )
        self._session.add(log)
        await self._session.flush()
        await self._session.refresh(log)
        return log

    async def list_paginated(
        self, params: PaginationParams
    ) -> tuple[list[AuditLog], int]:
        query = self._base_query(include_deleted=True)
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"created_at": AuditLog.created_at, "action": AuditLog.action},
            AuditLog.created_at,
        )
        return await self.paginate(params, query)
