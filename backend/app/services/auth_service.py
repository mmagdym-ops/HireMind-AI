from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AppError, UnauthorizedError
from app.core.permissions import RoleName
from app.core.redis import RedisService
from app.core.security import (
    create_access_token,
    create_refresh_token,
    generate_token,
    get_password_hash,
    validate_refresh_token,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)
from app.services.email_service import EmailService
from app.services.rbac_service import RBACService

TOKEN_BLACKLIST_PREFIX = "token:blacklist:"
REFRESH_TOKEN_PREFIX = "token:refresh:"


class AuthService:
    def __init__(
        self,
        session: AsyncSession,
        redis: RedisService | None = None,
    ) -> None:
        self._session = session
        self._user_repository = UserRepository(session)
        self._rbac = RBACService(session)
        self._email = EmailService()
        self._redis = redis

    async def register(self, payload: RegisterRequest) -> UserResponse:
        existing = await self._user_repository.get_by_email(payload.email)
        if existing is not None:
            raise AppError(
                message="Email already registered",
                code="email_exists",
                status_code=409,
            )

        verification_token = generate_token()
        user = await self._user_repository.create(
            email=payload.email,
            hashed_password=get_password_hash(payload.password),
            full_name=payload.full_name,
        )
        user.email_verification_token = verification_token
        await self._rbac.assign_role(user, RoleName.VIEWER)
        await self._session.refresh(user)
        self._email.send_verification_email(user.email, verification_token)
        return UserResponse.model_validate(user)

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self._authenticate(payload.email, payload.password)
        return await self._issue_tokens(user)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        if self._redis and await self._redis.exists(
            f"{TOKEN_BLACKLIST_PREFIX}{refresh_token}"
        ):
            raise UnauthorizedError("Token has been revoked")

        payload = validate_refresh_token(refresh_token)
        user_id = payload.get("sub")
        jti = payload.get("jti")
        if user_id is None:
            raise UnauthorizedError("Invalid token payload")

        if self._redis and jti and await self._redis.exists(
            f"{REFRESH_TOKEN_PREFIX}{jti}"
        ):
            raise UnauthorizedError("Refresh token already used")

        user = await self._user_repository.get_by_id(int(user_id))
        if user is None or not user.is_active:
            raise UnauthorizedError("User not found or inactive")

        if self._redis and jti:
            expire_seconds = settings.refresh_token_expire_days * 86400
            await self._redis.set(f"{REFRESH_TOKEN_PREFIX}{jti}", "1", expire_seconds)

        return await self._issue_tokens(user)

    async def logout(self, access_token: str, refresh_token: str | None = None) -> None:
        if self._redis is None:
            return
        expire_seconds = settings.access_token_expire_minutes * 60
        await self._redis.set(
            f"{TOKEN_BLACKLIST_PREFIX}{access_token}", "1", expire_seconds
        )
        if refresh_token:
            refresh_expire = settings.refresh_token_expire_days * 86400
            await self._redis.set(
                f"{TOKEN_BLACKLIST_PREFIX}{refresh_token}", "1", refresh_expire
            )

    async def forgot_password(self, payload: ForgotPasswordRequest) -> None:
        user = await self._user_repository.get_by_email(payload.email)
        if user is None:
            return
        token = generate_token()
        user.password_reset_token = token
        user.password_reset_expires_at = datetime.now(UTC) + timedelta(hours=1)
        await self._session.flush()
        self._email.send_password_reset_email(user.email, token)

    async def reset_password(self, payload: ResetPasswordRequest) -> None:
        from sqlalchemy import select

        result = await self._session.execute(
            select(User).where(
                User.password_reset_token == payload.token,
                User.deleted_at.is_(None),
            )
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise AppError(message="Invalid reset token", code="invalid_token")
        if (
            user.password_reset_expires_at is None
            or (
                user.password_reset_expires_at.replace(tzinfo=UTC)
                if user.password_reset_expires_at.tzinfo is None
                else user.password_reset_expires_at
            )
            < datetime.now(UTC)
        ):
            raise AppError(message="Reset token expired", code="token_expired")

        user.hashed_password = get_password_hash(payload.password)
        user.password_reset_token = None
        user.password_reset_expires_at = None
        await self._session.flush()

    async def verify_email(self, payload: VerifyEmailRequest) -> UserResponse:
        from sqlalchemy import select

        result = await self._session.execute(
            select(User).where(
                User.email_verification_token == payload.token,
                User.deleted_at.is_(None),
            )
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise AppError(message="Invalid verification token", code="invalid_token")

        user.email_verified = True
        user.email_verification_token = None
        await self._session.flush()
        await self._session.refresh(user)
        return UserResponse.model_validate(user)

    async def _authenticate(self, email: str, password: str) -> User:
        user = await self._user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("Account is inactive")
        return user

    async def _issue_tokens(self, user: User) -> TokenResponse:
        return TokenResponse(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    async def is_token_blacklisted(self, token: str) -> bool:
        if self._redis is None:
            return False
        return await self._redis.exists(f"{TOKEN_BLACKLIST_PREFIX}{token}")
