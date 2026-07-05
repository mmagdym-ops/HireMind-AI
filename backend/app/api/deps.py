from collections.abc import AsyncGenerator, Callable, Coroutine
from typing import Annotated, Any

from fastapi import Cookie, Depends, Header, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.redis import RedisService, get_redis
from app.core.security import TokenValidationError, validate_access_token
from app.db.session import get_db_session
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.rbac_service import RBACService

DbSession = Annotated[AsyncSession, Depends(get_db_session)]


async def get_redis_service() -> AsyncGenerator[RedisService, None]:
    client = await get_redis()
    yield RedisService(client)


RedisDep = Annotated[RedisService, Depends(get_redis_service)]


async def get_auth_service(
    session: DbSession,
    redis: RedisDep,
) -> AuthService:
    return AuthService(session, redis)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_rbac_service(session: DbSession) -> RBACService:
    return RBACService(session)


RBACServiceDep = Annotated[RBACService, Depends(get_rbac_service)]


async def get_current_user(
    session: DbSession,
    redis: RedisDep,
    authorization: Annotated[str | None, Header()] = None,
    access_token: Annotated[str | None, Cookie()] = None,
) -> User:
    token = None
    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
    elif access_token:
        token = access_token

    if not token:
        raise UnauthorizedError("Missing or invalid authorization")

    if await redis.exists(f"token:blacklist:{token}"):
        raise UnauthorizedError("Token has been revoked")

    try:
        payload = validate_access_token(token)
    except TokenValidationError as exc:
        raise UnauthorizedError(str(exc)) from exc

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedError("Invalid token payload")

    user = await RBACService(session).get_user_with_roles(int(user_id))
    if user is None or not user.is_active:
        raise UnauthorizedError("User not found or inactive")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_permission(permission_code: str) -> Callable[..., Coroutine[Any, Any, User]]:
    async def checker(current_user: CurrentUser) -> User:
        if not current_user.has_permission(permission_code):
            raise ForbiddenError(f"Missing permission: {permission_code}")
        return current_user

    return checker


def get_client_ip(request: Request) -> str | None:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return None
