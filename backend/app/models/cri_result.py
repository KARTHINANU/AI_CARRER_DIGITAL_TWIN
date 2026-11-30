import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Float, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class CRIResult(Base):
    __tablename__ = "cri_results"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    technical_score: Mapped[float] = mapped_column(Float, nullable=False)
    resume_score: Mapped[float] = mapped_column(Float, nullable=False)
    assessment_score: Mapped[float] = mapped_column(Float, nullable=False)
    communication_score: Mapped[float] = mapped_column(Float, nullable=False)
    project_certification_score: Mapped[float] = mapped_column(Float, nullable=False)
    cri_score: Mapped[float] = mapped_column(Float, nullable=False)
    weight_set_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("cri_weight_sets.id"), nullable=True)
    model_version: Mapped[str | None] = mapped_column(String, nullable=True)
    target_domain: Mapped[str | None] = mapped_column(String, nullable=True)
    target_role: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str | None] = mapped_column(String, nullable=True, default="complete")
    missing_components: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user: Mapped["User"] = relationship("User", back_populates="cri_results")
    weight_set: Mapped["CRIWeightSet"] = relationship("CRIWeightSet", back_populates="cri_results")
