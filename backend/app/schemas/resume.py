import uuid
from datetime import datetime
from pydantic import BaseModel, Field

class ResumeBase(BaseModel):
    pass

class ResumeUploadResponse(BaseModel):
    id: uuid.UUID
    file_name: str
    uploaded_at: datetime
    status: str
    ml_resume_score: float | None = None
    p_score: float | None = None
    r_breakdown: list[str] | None = None
    p_breakdown: list[str] | None = None
    model_version: str | None = None

    class Config:
        from_attributes = True

class ResumeResponse(ResumeUploadResponse):
    parsed_data: dict | None = None
    raw_text: str | None = None
