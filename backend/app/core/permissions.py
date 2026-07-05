from enum import StrEnum


class RoleName(StrEnum):
    ADMIN = "admin"
    HR_MANAGER = "hr_manager"
    RECRUITER = "recruiter"
    INTERVIEWER = "interviewer"
    VIEWER = "viewer"


class PermissionCode(StrEnum):
    USERS_READ = "users:read"
    USERS_WRITE = "users:write"
    USERS_DELETE = "users:delete"
    COMPANIES_READ = "companies:read"
    COMPANIES_WRITE = "companies:write"
    COMPANIES_DELETE = "companies:delete"
    CANDIDATES_READ = "candidates:read"
    CANDIDATES_WRITE = "candidates:write"
    CANDIDATES_DELETE = "candidates:delete"
    JOBS_READ = "jobs:read"
    JOBS_WRITE = "jobs:write"
    JOBS_DELETE = "jobs:delete"
    APPLICATIONS_READ = "applications:read"
    APPLICATIONS_WRITE = "applications:write"
    APPLICATIONS_DELETE = "applications:delete"
    SKILLS_READ = "skills:read"
    SKILLS_WRITE = "skills:write"
    INTERVIEWS_READ = "interviews:read"
    INTERVIEWS_WRITE = "interviews:write"
    RESUMES_READ = "resumes:read"
    RESUMES_WRITE = "resumes:write"
    NOTIFICATIONS_READ = "notifications:read"
    NOTIFICATIONS_WRITE = "notifications:write"
    SETTINGS_READ = "settings:read"
    SETTINGS_WRITE = "settings:write"
    AUDIT_READ = "audit:read"


ROLE_PERMISSIONS: dict[RoleName, set[PermissionCode]] = {
    RoleName.ADMIN: set(PermissionCode),
    RoleName.HR_MANAGER: {
        PermissionCode.USERS_READ,
        PermissionCode.COMPANIES_READ,
        PermissionCode.COMPANIES_WRITE,
        PermissionCode.CANDIDATES_READ,
        PermissionCode.CANDIDATES_WRITE,
        PermissionCode.JOBS_READ,
        PermissionCode.JOBS_WRITE,
        PermissionCode.APPLICATIONS_READ,
        PermissionCode.APPLICATIONS_WRITE,
        PermissionCode.SKILLS_READ,
        PermissionCode.SKILLS_WRITE,
        PermissionCode.INTERVIEWS_READ,
        PermissionCode.INTERVIEWS_WRITE,
        PermissionCode.RESUMES_READ,
        PermissionCode.RESUMES_WRITE,
        PermissionCode.NOTIFICATIONS_READ,
        PermissionCode.NOTIFICATIONS_WRITE,
        PermissionCode.SETTINGS_READ,
        PermissionCode.SETTINGS_WRITE,
        PermissionCode.AUDIT_READ,
    },
    RoleName.RECRUITER: {
        PermissionCode.CANDIDATES_READ,
        PermissionCode.CANDIDATES_WRITE,
        PermissionCode.JOBS_READ,
        PermissionCode.JOBS_WRITE,
        PermissionCode.APPLICATIONS_READ,
        PermissionCode.APPLICATIONS_WRITE,
        PermissionCode.SKILLS_READ,
        PermissionCode.INTERVIEWS_READ,
        PermissionCode.INTERVIEWS_WRITE,
        PermissionCode.RESUMES_READ,
        PermissionCode.RESUMES_WRITE,
        PermissionCode.NOTIFICATIONS_READ,
    },
    RoleName.INTERVIEWER: {
        PermissionCode.CANDIDATES_READ,
        PermissionCode.JOBS_READ,
        PermissionCode.APPLICATIONS_READ,
        PermissionCode.INTERVIEWS_READ,
        PermissionCode.INTERVIEWS_WRITE,
        PermissionCode.RESUMES_READ,
        PermissionCode.NOTIFICATIONS_READ,
    },
    RoleName.VIEWER: {
        PermissionCode.CANDIDATES_READ,
        PermissionCode.JOBS_READ,
        PermissionCode.APPLICATIONS_READ,
        PermissionCode.SKILLS_READ,
        PermissionCode.INTERVIEWS_READ,
        PermissionCode.RESUMES_READ,
        PermissionCode.NOTIFICATIONS_READ,
    },
}
