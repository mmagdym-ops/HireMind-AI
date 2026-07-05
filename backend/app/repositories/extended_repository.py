import hashlib
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.audit import Notification, Setting
from app.models.interview import InterviewResult, InterviewSchedule
from app.models.resume import ResumeFile, ResumeVersion
from app.repositories.base import BaseRepository
from app.schemas.pagination import PaginationParams


class InterviewRepository(BaseRepository[InterviewSchedule]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, InterviewSchedule)

    async def create(self, **kwargs: object) -> InterviewSchedule:
        schedule = InterviewSchedule(**kwargs)  # type: ignore[arg-type]
        self._session.add(schedule)
        await self._session.flush()
        await self._session.refresh(schedule)
        return schedule

    async def list_paginated(
        self, params: PaginationParams, candidate_id: int | None = None
    ) -> tuple[list[InterviewSchedule], int]:
        query = self._base_query()
        if candidate_id is not None:
            query = query.where(InterviewSchedule.candidate_id == candidate_id)
        return await self.paginate(params, query)

    async def create_result(self, **kwargs: object) -> InterviewResult:
        result = InterviewResult(**kwargs)  # type: ignore[arg-type]
        self._session.add(result)
        await self._session.flush()
        await self._session.refresh(result)
        return result


class ResumeRepository(BaseRepository[ResumeFile]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ResumeFile)

    async def save_file(
        self,
        candidate_id: int,
        original_filename: str,
        content: bytes,
        mime_type: str,
    ) -> ResumeFile:
        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)
        stored_filename = f"{uuid.uuid4()}_{original_filename}"
        file_path = upload_dir / stored_filename
        file_path.write_bytes(content)
        checksum = hashlib.sha256(content).hexdigest()

        resume = ResumeFile(
            candidate_id=candidate_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_path=str(file_path),
            mime_type=mime_type,
            file_size=len(content),
            checksum=checksum,
        )
        self._session.add(resume)
        await self._session.flush()
        await self._session.refresh(resume)

        version = ResumeVersion(
            resume_file_id=resume.id,
            version_number=1,
        )
        self._session.add(version)
        await self._session.flush()
        return resume

    async def list_paginated(
        self, params: PaginationParams, candidate_id: int | None = None
    ) -> tuple[list[ResumeFile], int]:
        query = self._base_query()
        if candidate_id is not None:
            query = query.where(ResumeFile.candidate_id == candidate_id)
        return await self.paginate(params, query)


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Notification)

    async def create(self, user_id: int, title: str, message: str, **kwargs: object) -> Notification:
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=str(kwargs.pop("notification_type", "info")),
            **kwargs,  # type: ignore[arg-type]
        )
        self._session.add(notification)
        await self._session.flush()
        await self._session.refresh(notification)
        return notification

    async def list_paginated(
        self, params: PaginationParams, user_id: int
    ) -> tuple[list[Notification], int]:
        query = self._base_query(include_deleted=True).where(
            Notification.user_id == user_id
        )
        return await self.paginate(params, query)

    async def mark_read(self, notification_id: int) -> Notification | None:
        notification = await self.get_by_id(notification_id)
        if notification:
            notification.is_read = True
            await self._session.flush()
        return notification


class SettingRepository(BaseRepository[Setting]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Setting)

    async def get_by_key(
        self, key: str, company_id: int | None = None
    ) -> Setting | None:
        from sqlalchemy import select

        query = select(Setting).where(Setting.key == key)
        if company_id is not None:
            query = query.where(Setting.company_id == company_id)
        else:
            query = query.where(Setting.company_id.is_(None))
        result = await self._session.execute(query)
        return result.scalar_one_or_none()

    async def upsert(
        self,
        key: str,
        value: str,
        company_id: int | None = None,
        **kwargs: object,
    ) -> Setting:
        setting = await self.get_by_key(key, company_id)
        if setting is None:
            setting = Setting(key=key, value=value, company_id=company_id, **kwargs)  # type: ignore[arg-type]
            self._session.add(setting)
        else:
            setting.value = value
        await self._session.flush()
        await self._session.refresh(setting)
        return setting

    async def list_paginated(
        self, params: PaginationParams, company_id: int | None = None
    ) -> tuple[list[Setting], int]:
        query = self._base_query(include_deleted=True)
        if company_id is not None:
            query = query.where(Setting.company_id == company_id)
        return await self.paginate(params, query)
