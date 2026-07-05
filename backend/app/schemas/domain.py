import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = None
    phone: str | None = None
    company_id: int | None = None


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    is_active: bool | None = None
    company_id: int | None = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    email: EmailStr
    full_name: str | None
    phone: str | None
    is_active: bool
    email_verified: bool
    company_id: int | None
    created_at: datetime
    updated_at: datetime


class CompanyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    slug: str | None = None
    description: str | None = None
    website: str | None = None
    industry: str | None = None
    size: str | None = None


class CompanyUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    website: str | None = None
    industry: str | None = None
    size: str | None = None
    is_active: bool | None = None


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    name: str
    slug: str
    description: str | None
    website: str | None
    industry: str | None
    size: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CandidateCreate(BaseModel):
    email: EmailStr
    full_name: str
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    summary: str | None = None
    years_of_experience: int | None = None


class CandidateUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    location: str | None = None
    headline: str | None = None
    summary: str | None = None
    years_of_experience: int | None = None


class CandidateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    email: EmailStr
    full_name: str
    phone: str | None
    location: str | None
    headline: str | None
    summary: str | None
    years_of_experience: int | None
    created_at: datetime
    updated_at: datetime


class JobCreate(BaseModel):
    company_id: int
    title: str
    description: str
    requirements: str | None = None
    location: str | None = None
    employment_type: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    status: str = "draft"
    recruiter_id: int | None = None


class JobUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    requirements: str | None = None
    location: str | None = None
    employment_type: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    status: str | None = None
    recruiter_id: int | None = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    company_id: int
    recruiter_id: int | None
    title: str
    description: str
    requirements: str | None
    location: str | None
    employment_type: str | None
    salary_min: int | None
    salary_max: int | None
    status: str
    created_at: datetime
    updated_at: datetime


class ApplicationCreate(BaseModel):
    candidate_id: int
    job_id: int
    cover_letter: str | None = None


class ApplicationUpdate(BaseModel):
    status: str | None = None
    cover_letter: str | None = None
    match_score: float | None = None
    notes: str | None = None


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    candidate_id: int
    job_id: int
    status: str
    cover_letter: str | None
    match_score: float | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class SkillCreate(BaseModel):
    name: str
    category: str | None = None


class SkillUpdate(BaseModel):
    name: str | None = None
    category: str | None = None


class SkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    name: str
    category: str | None
    created_at: datetime
    updated_at: datetime


class InterviewCreate(BaseModel):
    candidate_id: int
    scheduled_at: datetime
    application_id: int | None = None
    interviewer_id: int | None = None
    duration_minutes: int = 60
    interview_type: str = "video"
    location: str | None = None
    notes: str | None = None


class InterviewUpdate(BaseModel):
    scheduled_at: datetime | None = None
    interviewer_id: int | None = None
    duration_minutes: int | None = None
    interview_type: str | None = None
    location: str | None = None
    status: str | None = None
    notes: str | None = None


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    candidate_id: int
    application_id: int | None
    interviewer_id: int | None
    scheduled_at: datetime
    duration_minutes: int
    interview_type: str
    location: str | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    candidate_id: int
    original_filename: str
    mime_type: str
    file_size: int
    created_at: datetime
    updated_at: datetime


class NotificationCreate(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: str = "info"
    link: str | None = None


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    user_id: int
    title: str
    message: str
    notification_type: str
    is_read: bool
    link: str | None
    created_at: datetime
    updated_at: datetime


class SettingCreate(BaseModel):
    key: str
    value: str
    company_id: int | None = None
    value_type: str = "string"
    description: str | None = None


class SettingUpdate(BaseModel):
    value: str | None = None
    value_type: str | None = None
    description: str | None = None


class SettingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: uuid.UUID
    id: int
    company_id: int | None
    key: str
    value: str
    value_type: str
    description: str | None
    created_at: datetime
    updated_at: datetime
