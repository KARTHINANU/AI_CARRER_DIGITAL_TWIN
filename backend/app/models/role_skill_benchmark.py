import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, DateTime, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class RoleSkillBenchmark(Base):
    __tablename__ = "role_skill_benchmarks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    domain: Mapped[str] = mapped_column(String, nullable=False, index=True)
    role: Mapped[str] = mapped_column(String, nullable=False, index=True)
    skill_name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    skill_category: Mapped[str] = mapped_column(String, nullable=False)
    required_level: Mapped[float | None] = mapped_column(Float, nullable=True)
    importance_weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String, nullable=False)
    source_version: Mapped[str] = mapped_column(String, nullable=False)
    source_reference: Mapped[str | None] = mapped_column(String, nullable=True)
    source_skill_id: Mapped[str | None] = mapped_column(String, nullable=True)
    source_occupation_id: Mapped[str | None] = mapped_column(String, nullable=True)
    source_occupation_title: Mapped[str | None] = mapped_column(String, nullable=True)
    mapping_method: Mapped[str | None] = mapped_column(String, nullable=True)
    mapping_confidence: Mapped[str | None] = mapped_column(String, nullable=True)
    source_skill_name: Mapped[str | None] = mapped_column(String, nullable=True)
    source_original_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    source_original_scale: Mapped[str | None] = mapped_column(String, nullable=True)
    source_relation_type: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint('role', 'skill_name', 'source_version', name='uq_role_skill_source_version'),
        Index('ix_role_skill_benchmarks_role_skill', 'role', 'skill_name'),
    )
