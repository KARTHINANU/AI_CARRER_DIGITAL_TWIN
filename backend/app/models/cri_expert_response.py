import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

class CRIExpertResponse(Base):
    __tablename__ = "cri_expert_responses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    respondent_role: Mapped[str] = mapped_column(String, nullable=False)
    experience_level: Mapped[str] = mapped_column(String, nullable=False)
    technical_skill_rating: Mapped[float] = mapped_column(Float, nullable=False)
    resume_quality_rating: Mapped[float] = mapped_column(Float, nullable=False)
    coding_rating: Mapped[float] = mapped_column(Float, nullable=False)
    interview_communication_rating: Mapped[float] = mapped_column(Float, nullable=False)
    projects_certification_rating: Mapped[float] = mapped_column(Float, nullable=False)
    collective_measure_rating: Mapped[float | None] = mapped_column(Float, nullable=True)
    other_factors: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
