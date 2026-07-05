import uuid as uuid_pkg
from datetime import datetime
from typing import Any

from sqlalchemy import CHAR, DateTime, TypeDecorator, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column


class GUID(TypeDecorator[Any]):
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(
        self, value: uuid_pkg.UUID | str | None, dialect: Any
    ) -> str | None:
        if value is None:
            return None
        return str(value)

    def process_result_value(
        self, value: str | None, dialect: Any
    ) -> uuid_pkg.UUID | None:
        if value is None:
            return None
        return uuid_pkg.UUID(value)


class UUIDMixin:
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(
        GUID(),
        default=uuid_pkg.uuid4,
        unique=True,
        index=True,
        nullable=False,
    )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True,
    )

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
