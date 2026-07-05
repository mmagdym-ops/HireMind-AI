import re
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.company import Company
from app.repositories.base import BaseRepository
from app.schemas.pagination import PaginationParams


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "company"


class CompanyRepository(BaseRepository[Company]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Company)

    async def create(self, name: str, **kwargs: object) -> Company:
        slug = kwargs.pop("slug", None)
        if not slug:
            slug = slugify(name)
        company = Company(name=name, slug=str(slug), **kwargs)  # type: ignore[arg-type]
        self._session.add(company)
        await self._session.flush()
        await self._session.refresh(company)
        return company

    async def list_paginated(self, params: PaginationParams) -> tuple[list[Company], int]:
        query = self._base_query()
        query = self._apply_search(
            query, params.search, [Company.name, Company.slug]  # type: ignore[list-item]
        )
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"name": Company.name, "created_at": Company.created_at},
            Company.created_at,
        )
        return await self.paginate(params, query)
