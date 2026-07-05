from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.api.deps import CurrentUser, DbSession, require_permission
from app.api.pagination import PaginationDep
from app.core.exceptions import NotFoundError
from app.models.user import User
from app.repositories.company_repository import CompanyRepository
from app.repositories.domain_repository import (
    ApplicationRepository,
    CandidateRepository,
    JobRepository,
    SkillRepository,
)
from app.repositories.extended_repository import (
    InterviewRepository,
    NotificationRepository,
    ResumeRepository,
    SettingRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.domain import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
    CandidateCreate,
    CandidateResponse,
    CandidateUpdate,
    CompanyCreate,
    CompanyResponse,
    CompanyUpdate,
    InterviewCreate,
    InterviewResponse,
    InterviewUpdate,
    JobCreate,
    JobResponse,
    JobUpdate,
    NotificationCreate,
    NotificationResponse,
    ResumeResponse,
    SettingCreate,
    SettingResponse,
    SettingUpdate,
    SkillCreate,
    SkillResponse,
    SkillUpdate,
    UserCreate,
    UserResponse,
    UserUpdate,
)
from app.schemas.pagination import PaginatedResponse
from app.core.security import get_password_hash

router = APIRouter()


@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def list_users(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("users:read"))],
) -> PaginatedResponse[UserResponse]:
    items, total = await UserRepository(session).list_paginated(params)
    return PaginatedResponse.build(
        [UserResponse.model_validate(u) for u in items], total, params.page, params.page_size
    )


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("users:write"))],
) -> UserResponse:
    user = await UserRepository(session).create(
        payload.email, get_password_hash(payload.password), payload.full_name
    )
    if payload.phone:
        user.phone = payload.phone
    if payload.company_id:
        user.company_id = payload.company_id
    await session.flush()
    return UserResponse.model_validate(user)


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("users:read"))],
) -> UserResponse:
    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")
    return UserResponse.model_validate(user)


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    payload: UserUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("users:write"))],
) -> UserResponse:
    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    await session.flush()
    return UserResponse.model_validate(user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("users:delete"))],
) -> None:
    user = await UserRepository(session).get_by_id(user_id)
    if user is None:
        raise NotFoundError("User not found")
    await UserRepository(session).soft_delete(user)


@router.get("/companies", response_model=PaginatedResponse[CompanyResponse])
async def list_companies(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("companies:read"))],
) -> PaginatedResponse[CompanyResponse]:
    items, total = await CompanyRepository(session).list_paginated(params)
    return PaginatedResponse.build(
        [CompanyResponse.model_validate(c) for c in items], total, params.page, params.page_size
    )


@router.post("/companies", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    payload: CompanyCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("companies:write"))],
) -> CompanyResponse:
    company = await CompanyRepository(session).create(**payload.model_dump(exclude_none=True))
    return CompanyResponse.model_validate(company)


@router.get("/companies/{company_id}", response_model=CompanyResponse)
async def get_company(
    company_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("companies:read"))],
) -> CompanyResponse:
    company = await CompanyRepository(session).get_by_id(company_id)
    if company is None:
        raise NotFoundError("Company not found")
    return CompanyResponse.model_validate(company)


@router.patch("/companies/{company_id}", response_model=CompanyResponse)
async def update_company(
    company_id: int,
    payload: CompanyUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("companies:write"))],
) -> CompanyResponse:
    company = await CompanyRepository(session).get_by_id(company_id)
    if company is None:
        raise NotFoundError("Company not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    await session.flush()
    return CompanyResponse.model_validate(company)


@router.delete("/companies/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("companies:delete"))],
) -> None:
    company = await CompanyRepository(session).get_by_id(company_id)
    if company is None:
        raise NotFoundError("Company not found")
    await CompanyRepository(session).soft_delete(company)


@router.get("/candidates", response_model=PaginatedResponse[CandidateResponse])
async def list_candidates(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("candidates:read"))],
) -> PaginatedResponse[CandidateResponse]:
    items, total = await CandidateRepository(session).list_paginated(params)
    return PaginatedResponse.build(
        [CandidateResponse.model_validate(c) for c in items], total, params.page, params.page_size
    )


@router.post("/candidates", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
async def create_candidate(
    payload: CandidateCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("candidates:write"))],
) -> CandidateResponse:
    candidate = await CandidateRepository(session).create(**payload.model_dump())
    return CandidateResponse.model_validate(candidate)


@router.get("/candidates/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("candidates:read"))],
) -> CandidateResponse:
    candidate = await CandidateRepository(session).get_by_id(candidate_id)
    if candidate is None:
        raise NotFoundError("Candidate not found")
    return CandidateResponse.model_validate(candidate)


@router.patch("/candidates/{candidate_id}", response_model=CandidateResponse)
async def update_candidate(
    candidate_id: int,
    payload: CandidateUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("candidates:write"))],
) -> CandidateResponse:
    candidate = await CandidateRepository(session).get_by_id(candidate_id)
    if candidate is None:
        raise NotFoundError("Candidate not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(candidate, field, value)
    await session.flush()
    return CandidateResponse.model_validate(candidate)


@router.delete("/candidates/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_candidate(
    candidate_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("candidates:delete"))],
) -> None:
    candidate = await CandidateRepository(session).get_by_id(candidate_id)
    if candidate is None:
        raise NotFoundError("Candidate not found")
    await CandidateRepository(session).soft_delete(candidate)


@router.get("/jobs", response_model=PaginatedResponse[JobResponse])
async def list_jobs(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("jobs:read"))],
    company_id: int | None = None,
    status_filter: str | None = None,
) -> PaginatedResponse[JobResponse]:
    items, total = await JobRepository(session).list_paginated(
        params, company_id=company_id, status=status_filter
    )
    return PaginatedResponse.build(
        [JobResponse.model_validate(j) for j in items], total, params.page, params.page_size
    )


@router.post("/jobs", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    payload: JobCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("jobs:write"))],
) -> JobResponse:
    job = await JobRepository(session).create(**payload.model_dump())
    return JobResponse.model_validate(job)


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("jobs:read"))],
) -> JobResponse:
    job = await JobRepository(session).get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found")
    return JobResponse.model_validate(job)


@router.patch("/jobs/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    payload: JobUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("jobs:write"))],
) -> JobResponse:
    job = await JobRepository(session).get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, field, value)
    await session.flush()
    return JobResponse.model_validate(job)


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: int,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("jobs:delete"))],
) -> None:
    job = await JobRepository(session).get_by_id(job_id)
    if job is None:
        raise NotFoundError("Job not found")
    await JobRepository(session).soft_delete(job)


@router.get("/applications", response_model=PaginatedResponse[ApplicationResponse])
async def list_applications(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("applications:read"))],
    job_id: int | None = None,
    candidate_id: int | None = None,
    status_filter: str | None = None,
) -> PaginatedResponse[ApplicationResponse]:
    items, total = await ApplicationRepository(session).list_paginated(
        params, job_id=job_id, candidate_id=candidate_id, status=status_filter
    )
    return PaginatedResponse.build(
        [ApplicationResponse.model_validate(a) for a in items], total, params.page, params.page_size
    )


@router.post("/applications", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("applications:write"))],
) -> ApplicationResponse:
    application = await ApplicationRepository(session).create(**payload.model_dump())
    return ApplicationResponse.model_validate(application)


@router.patch("/applications/{application_id}", response_model=ApplicationResponse)
async def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("applications:write"))],
) -> ApplicationResponse:
    application = await ApplicationRepository(session).get_by_id(application_id)
    if application is None:
        raise NotFoundError("Application not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    await session.flush()
    return ApplicationResponse.model_validate(application)


@router.get("/skills", response_model=PaginatedResponse[SkillResponse])
async def list_skills(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("skills:read"))],
) -> PaginatedResponse[SkillResponse]:
    items, total = await SkillRepository(session).list_paginated(params)
    return PaginatedResponse.build(
        [SkillResponse.model_validate(s) for s in items], total, params.page, params.page_size
    )


@router.post("/skills", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
async def create_skill(
    payload: SkillCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("skills:write"))],
) -> SkillResponse:
    skill = await SkillRepository(session).create(**payload.model_dump())
    return SkillResponse.model_validate(skill)


@router.get("/interviews", response_model=PaginatedResponse[InterviewResponse])
async def list_interviews(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("interviews:read"))],
    candidate_id: int | None = None,
) -> PaginatedResponse[InterviewResponse]:
    items, total = await InterviewRepository(session).list_paginated(
        params, candidate_id=candidate_id
    )
    return PaginatedResponse.build(
        [InterviewResponse.model_validate(i) for i in items], total, params.page, params.page_size
    )


@router.post("/interviews", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
async def create_interview(
    payload: InterviewCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("interviews:write"))],
) -> InterviewResponse:
    interview = await InterviewRepository(session).create(**payload.model_dump())
    return InterviewResponse.model_validate(interview)


@router.patch("/interviews/{interview_id}", response_model=InterviewResponse)
async def update_interview(
    interview_id: int,
    payload: InterviewUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("interviews:write"))],
) -> InterviewResponse:
    interview = await InterviewRepository(session).get_by_id(interview_id)
    if interview is None:
        raise NotFoundError("Interview not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(interview, field, value)
    await session.flush()
    return InterviewResponse.model_validate(interview)


@router.get("/resumes", response_model=PaginatedResponse[ResumeResponse])
async def list_resumes(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("resumes:read"))],
    candidate_id: int | None = None,
) -> PaginatedResponse[ResumeResponse]:
    items, total = await ResumeRepository(session).list_paginated(
        params, candidate_id=candidate_id
    )
    return PaginatedResponse.build(
        [ResumeResponse.model_validate(r) for r in items], total, params.page, params.page_size
    )


@router.post("/resumes/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    session: DbSession,
    _: Annotated[User, Depends(require_permission("resumes:write"))],
    candidate_id: int = Form(...),
    file: UploadFile = File(...),
) -> ResumeResponse:
    content = await file.read()
    resume = await ResumeRepository(session).save_file(
        candidate_id=candidate_id,
        original_filename=file.filename or "resume.pdf",
        content=content,
        mime_type=file.content_type or "application/octet-stream",
    )
    return ResumeResponse.model_validate(resume)


@router.get("/notifications", response_model=PaginatedResponse[NotificationResponse])
async def list_notifications(
    session: DbSession,
    current_user: CurrentUser,
    params: PaginationDep,
) -> PaginatedResponse[NotificationResponse]:
    items, total = await NotificationRepository(session).list_paginated(
        params, user_id=current_user.id
    )
    return PaginatedResponse.build(
        [NotificationResponse.model_validate(n) for n in items], total, params.page, params.page_size
    )


@router.post("/notifications", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
async def create_notification(
    payload: NotificationCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("notifications:write"))],
) -> NotificationResponse:
    notification = await NotificationRepository(session).create(**payload.model_dump())
    return NotificationResponse.model_validate(notification)


@router.patch("/notifications/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_read(
    notification_id: int,
    session: DbSession,
    current_user: CurrentUser,
) -> NotificationResponse:
    notification = await NotificationRepository(session).mark_read(notification_id)
    if notification is None or notification.user_id != current_user.id:
        raise NotFoundError("Notification not found")
    return NotificationResponse.model_validate(notification)


@router.get("/settings", response_model=PaginatedResponse[SettingResponse])
async def list_settings(
    session: DbSession,
    params: PaginationDep,
    _: Annotated[User, Depends(require_permission("settings:read"))],
    company_id: int | None = None,
) -> PaginatedResponse[SettingResponse]:
    items, total = await SettingRepository(session).list_paginated(params, company_id)
    return PaginatedResponse.build(
        [SettingResponse.model_validate(s) for s in items], total, params.page, params.page_size
    )


@router.post("/settings", response_model=SettingResponse, status_code=status.HTTP_201_CREATED)
async def create_setting(
    payload: SettingCreate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("settings:write"))],
) -> SettingResponse:
    setting = await SettingRepository(session).upsert(**payload.model_dump())
    return SettingResponse.model_validate(setting)


@router.patch("/settings/{setting_id}", response_model=SettingResponse)
async def update_setting(
    setting_id: int,
    payload: SettingUpdate,
    session: DbSession,
    _: Annotated[User, Depends(require_permission("settings:write"))],
) -> SettingResponse:
    setting = await SettingRepository(session).get_by_id(setting_id)
    if setting is None:
        raise NotFoundError("Setting not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(setting, field, value)
    await session.flush()
    return SettingResponse.model_validate(setting)
