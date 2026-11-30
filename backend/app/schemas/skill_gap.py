from typing import List, Optional
from pydantic import BaseModel, ConfigDict

class StudentSkillEvidence(BaseModel):
    skill_name: str
    normalized_skill_name: str
    evidence_sources: List[str]
    evidence_strength: float
    numeric_level: Optional[float] = None
    confidence: float
    source_details: dict
    
    model_config = ConfigDict(from_attributes=True)

class SkillGap(BaseModel):
    skill_name: str
    skill_category: str
    role: str
    benchmark_source: str
    benchmark_source_version: str
    benchmark_type: str
    required_level: Optional[float] = None
    student_level: Optional[float] = None
    evidence_present: bool
    evidence_sources: List[str]
    source_relation_type: Optional[str] = None
    gap_type: str
    gap_magnitude: float
    severity: str
    priority_score: float
    explanation: str

class SkillGapResponse(BaseModel):
    target_role: str
    target_domain: Optional[str] = None
    benchmark_sources: List[str]
    total_required_skills: int
    matched_skills: int
    missing_skills: int
    competency_gaps: int
    optional_gaps: int
    high_priority_gaps: int
    gaps: List[SkillGap]
