from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.mixins import SoftDeleteMixin, TimestampMixin, UUIDMixin


class ResumeFile(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "resume_files"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"),
        index=True,
    )
    original_filename: Mapped[str] = mapped_column(String(255))
    stored_filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    mime_type: Mapped[str] = mapped_column(String(100))
    file_size: Mapped[int] = mapped_column(Integer)
    checksum: Mapped[str | None] = mapped_column(String(64), nullable=True)

    candidate: Mapped["Candidate"] = relationship(back_populates="resume_files")
    versions: Mapped[list["ResumeVersion"]] = relationship(
        back_populates="resume_file",
        cascade="all, delete-orphan",
    )


class ResumeVersion(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "resume_versions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    resume_file_id: Mapped[int] = mapped_column(
        ForeignKey("resume_files.id", ondelete="CASCADE"),
        index=True,
    )
    version_number: Mapped[int] = mapped_column(Integer, default=1)
    parsed_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    parsed_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    parser_version: Mapped[str | None] = mapped_column(String(50), nullable=True)

    resume_file: Mapped[ResumeFile] = relationship(back_populates="versions")
    ml_predictions: Mapped[list["MLPrediction"]] = relationship(
        back_populates="resume_version",
    )
