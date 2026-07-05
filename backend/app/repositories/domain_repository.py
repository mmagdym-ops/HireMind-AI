from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Application, Candidate, Job
from app.models.skill import Skill
from app.repositories.base import BaseRepository
from app.schemas.pagination import PaginationParams


class CandidateRepository(BaseRepository[Candidate]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Candidate)

    async def create(self, email: str, full_name: str, **kwargs: object) -> Candidate:
        candidate = Candidate(email=email.lower(), full_name=full_name, **kwargs)  # type: ignore[arg-type]
        self._session.add(candidate)
        await self._session.flush()
        await self._session.refresh(candidate)
        return candidate

    async def list_paginated(
        self, params: PaginationParams
    ) -> tuple[list[Candidate], int]:
        query = self._base_query()
        query = self._apply_search(
            query,
            params.search,
            [Candidate.full_name, Candidate.email],  # type: ignore[list-item]
        )
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"full_name": Candidate.full_name, "created_at": Candidate.created_at},
            Candidate.created_at,
        )
        return await self.paginate(params, query)


class JobRepository(BaseRepository[Job]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Job)

    async def create(self, company_id: int, title: str, description: str, **kwargs: object) -> Job:
        job = Job(
            company_id=company_id,
            title=title,
            description=description,
            **kwargs,  # type: ignore[arg-type]
        )
        self._session.add(job)
        await self._session.flush()
        await self._session.refresh(job)
        return job

    async def list_paginated(
        self,
        params: PaginationParams,
        company_id: int | None = None,
        status: str | None = None,
    ) -> tuple[list[Job], int]:
        query = self._base_query()
        if company_id is not None:
            query = query.where(Job.company_id == company_id)
        if status is not None:
            query = query.where(Job.status == status)
        query = self._apply_search(
            query, params.search, [Job.title, Job.location]  # type: ignore[list-item]
        )
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"title": Job.title, "created_at": Job.created_at},
            Job.created_at,
        )
        return await self.paginate(params, query)


class ApplicationRepository(BaseRepository[Application]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Application)

    async def create(
        self, candidate_id: int, job_id: int, **kwargs: object
    ) -> Application:
        application = Application(
            candidate_id=candidate_id,
            job_id=job_id,
            **kwargs,  # type: ignore[arg-type]
        )
        self._session.add(application)
        await self._session.flush()
        await self._session.refresh(application)
        return application

    async def list_paginated(
        self,
        params: PaginationParams,
        job_id: int | None = None,
        candidate_id: int | None = None,
        status: str | None = None,
    ) -> tuple[list[Application], int]:
        query = self._base_query()
        if job_id is not None:
            query = query.where(Application.job_id == job_id)
        if candidate_id is not None:
            query = query.where(Application.candidate_id == candidate_id)
        if status is not None:
            query = query.where(Application.status == status)
        query = self._apply_sort(
            query,
            params.sort_by,
            params.sort_order,
            {"created_at": Application.created_at, "status": Application.status},
            Application.created_at,
        )
        return await self.paginate(params, query)


class SkillRepository(BaseRepository[Skill]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Skill)

    async def get_by_name(self, name: str) -> Skill | None:
        from sqlalchemy import select

        result = await self._session.execute(
            select(Skill).where(Skill.name == name.lower())
        )
        return result.scalar_one_or_none()

    async def create(self, name: str, **kwargs: object) -> Skill:
        skill = Skill(name=name.lower(), **kwargs)  # type: ignore[arg-type]
        self._session.add(skill)
        await self._session.flush()
        await self._session.refresh(skill)
        return skill

    async def list_paginated(self, params: PaginationParams) -> tuple[list[Skill], int]:
        query = self._base_query(include_deleted=True)
        query = self._apply_search(
            query, params.search, [Skill.name, Skill.category]  # type: ignore[list-item]
        )
        return await self.paginate(params, query)
