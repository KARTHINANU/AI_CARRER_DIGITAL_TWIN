from typing import List, Optional
from pydantic import BaseModel

class RecommendationItem(BaseModel):
    rank: int
    action_type: str
    skill_name: Optional[str] = None
    title: str
    predicted_score: float
    priority: str
    reason: str
    supporting_gap: str
    benchmark_source: str = "ROLE_BENCHMARK"
    difficulty_level: int = 2
    estimated_effort_hours: int = 20
    prerequisites: Optional[List[str]] = []

class RoadmapStep(BaseModel):
    week_range: str
    week_start: int
    week_end: int
    title: str
    description: str
    focus_skill: Optional[str] = None
    action_type: Optional[str] = None

class RecommendationResponse(BaseModel):
    target_role: str
    target_domain: Optional[str] = None
    cri: float
    recommendation_status: str
    missing_components: Optional[List[str]] = None
    model_version: str
    recommendations: List[RecommendationItem]
    roadmap: Optional[List[RoadmapStep]] = None
