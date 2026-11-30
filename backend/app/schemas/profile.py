import uuid
from pydantic import BaseModel, Field

class ProfileBase(BaseModel):
    degree: str | None = None
    branch: str | None = None
    cgpa: float | None = Field(None, ge=0.0, le=10.0)
    graduation_year: int | None = Field(None, ge=1970, le=2100)
    target_domain: str | None = None
    target_role: str | None = None

class ProfileCreate(ProfileBase):
    pass

class ProfileUpdate(ProfileBase):
    pass

class ProfileResponse(ProfileBase):
    id: uuid.UUID
    user_id: uuid.UUID

    class Config:
        from_attributes = True
