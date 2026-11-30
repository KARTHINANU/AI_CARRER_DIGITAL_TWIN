from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from uuid import UUID
from datetime import datetime

class RoleSkillBenchmarkBase(BaseModel):
    domain: str
    role: str
    skill_name: str
    skill_category: str
    required_level: Optional[float] = Field(None, description="Normalized 0-5 level")
    importance_weight: Optional[float] = Field(None, description="Normalized 0-1 weight")
    source: str
    source_version: str
    source_reference: Optional[str] = None
    source_skill_id: Optional[str] = None
    source_occupation_id: Optional[str] = None
    source_occupation_title: Optional[str] = None
    mapping_method: Optional[str] = None
    mapping_confidence: Optional[str] = None
    source_skill_name: Optional[str] = None
    source_original_value: Optional[float] = None
    source_original_scale: Optional[str] = None
    source_relation_type: Optional[str] = None


class RoleSkillBenchmarkCreate(RoleSkillBenchmarkBase):
    pass

class RoleSkillBenchmarkRead(RoleSkillBenchmarkBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class RoleSkillBenchmarkList(BaseModel):
    items: list[RoleSkillBenchmarkRead]
    total: int
