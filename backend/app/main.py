from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.api.v1.router import api_v1_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.redis import close_redis
from app.db.session import AsyncSessionLocal
from app.middleware.logging import RateLimitMiddleware, RequestLoggingMiddleware
from app.schemas.common import ErrorResponse
from app.services.rbac_service import RBACService

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_application: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting %s (%s)", settings.app_name, settings.app_env)
    if not settings.is_testing:
        try:
            async with AsyncSessionLocal() as session:
                rbac = RBACService(session)
                await rbac.seed_roles_and_permissions()
                await session.commit()
        except Exception:
            logger.exception("Failed to seed roles and permissions on startup")
    yield
    await close_redis()
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        openapi_url="/openapi.json" if settings.debug else None,
        lifespan=lifespan,
    )

    application.add_middleware(RateLimitMiddleware)
    application.add_middleware(RequestLoggingMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(application)

    @application.exception_handler(RequestValidationError)
    async def validation_handler(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                detail=str(exc.errors()),
                code="validation_error",
            ).model_dump(),
        )

    @application.exception_handler(IntegrityError)
    async def integrity_handler(
        _request: Request, _exc: IntegrityError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=ErrorResponse(
                detail="Database integrity constraint violated",
                code="integrity_error",
            ).model_dump(),
        )

    application.include_router(api_v1_router, prefix=settings.api_v1_prefix)
    return application


app = create_app()
