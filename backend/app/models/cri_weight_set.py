import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, Integer, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class CRIWeightSet(Base):
    __tablename__ = "cri_weight_sets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    version: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    technical_weight: Mapped[float] = mapped_column(Float, nullable=False)
    resume_weight: Mapped[float] = mapped_column(Float, nullable=False)
    coding_weight: Mapped[float] = mapped_column(Float, nullable=False)
    interview_communication_weight: Mapped[float] = mapped_column(Float, nullable=False)
    projects_certification_weight: Mapped[float] = mapped_column(Float, nullable=False)
    
    technical_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    resume_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    coding_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    interview_communication_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    projects_certification_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    respondent_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    collective_measure_average: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[str | None] = mapped_column(String, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    cri_results: Mapped[list["CRIResult"]] = relationship("CRIResult", back_populates="weight_set")
    cri_history: Mapped[list["CRIHistory"]] = relationship("CRIHistory", back_populates="weight_set")
