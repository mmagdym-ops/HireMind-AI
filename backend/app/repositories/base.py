from datetime import UTC, datetime
from typing import Any, Generic, TypeVar

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute

from app.db.base import Base
from app.schemas.pagination import PaginationParams, SortOrder

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    def __init__(self, session: AsyncSession, model: type[ModelT]) -> None:
        self._session = session
        self._model = model

    def _base_query(self, include_deleted: bool = False) -> Select[tuple[ModelT]]:
        query = select(self._model)
        if not include_deleted and hasattr(self._model, "deleted_at"):
            query = query.where(self._model.deleted_at.is_(None))  # type: ignore[attr-defined]
        return query

    async def get_by_id(self, entity_id: int) -> ModelT | None:
        result = await self._session.execute(
            self._base_query().where(self._model.id == entity_id)  # type: ignore[attr-defined]
        )
        return result.scalar_one_or_none()

    async def get_by_uuid(self, entity_uuid: str) -> ModelT | None:
        result = await self._session.execute(
            self._base_query().where(self._model.uuid == entity_uuid)  # type: ignore[attr-defined]
        )
        return result.scalar_one_or_none()

    async def count(self, query: Select[tuple[ModelT]] | None = None) -> int:
        base = query if query is not None else self._base_query()
        count_query = select(func.count()).select_from(base.subquery())
        result = await self._session.execute(count_query)
        return int(result.scalar_one())

    async def soft_delete(self, entity: ModelT) -> ModelT:
        if hasattr(entity, "deleted_at"):
            entity.deleted_at = datetime.now(UTC)  # type: ignore[attr-defined]
            await self._session.flush()
        return entity

    def _apply_search(
        self,
        query: Select[tuple[ModelT]],
        search: str | None,
        fields: list[InstrumentedAttribute[Any]],
    ) -> Select[tuple[ModelT]]:
        if not search:
            return query
        pattern = f"%{search}%"
        conditions = [field.ilike(pattern) for field in fields]
        return query.where(or_(*conditions))

    def _apply_sort(
        self,
        query: Select[tuple[ModelT]],
        sort_by: str | None,
        sort_order: SortOrder,
        allowed_fields: dict[str, InstrumentedAttribute[Any]],
        default: InstrumentedAttribute[Any],
    ) -> Select[tuple[ModelT]]:
        column = allowed_fields.get(sort_by or "", default)
        if sort_order == SortOrder.ASC:
            return query.order_by(column.asc())
        return query.order_by(column.desc())

    async def paginate(
        self,
        params: PaginationParams,
        query: Select[tuple[ModelT]] | None = None,
    ) -> tuple[list[ModelT], int]:
        base = query if query is not None else self._base_query()
        total = await self.count(base)
        offset = (params.page - 1) * params.page_size
        result = await self._session.execute(
            base.offset(offset).limit(params.page_size)
        )
        return list(result.scalars().all()), total
