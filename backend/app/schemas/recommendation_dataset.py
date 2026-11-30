import uuid
from typing import List, Optional
from pydantic import BaseModel, Field

# -------------------------------------------------------------------
# STEP 4A: ML Recommendation Engine Schema Definition
# This defines the data models for the personalized ranking problem.
# -------------------------------------------------------------------

class CandidateAction(BaseModel):
    """
    Defines a potential intervention or action a student can take
    to improve their Career Readiness or address a skill gap.
    """
    action_id: str
    action_type: str = Field(..., description="E.g., SKILL_LEARNING, CODING_PRACTICE, PROJECT, CERTIFICATION")
    skill_name: Optional[str] = None
    target_role: Optional[str] = None
    difficulty_level: int = Field(..., ge=1, le=5)
    estimated_effort_hours: float
    prerequisite_skills: List[str] = []
    expected_outcome_description: str

class StudentFeatureVector(BaseModel):
    """
    Represents the student's current state based ONLY on available system data.
    """
    # Target Context
    target_domain: Optional[str] = None
    target_role: Optional[str] = None
    
    # CRI & Component Scores
    overall_cri: float = 0.0
    technical_score: float = 0.0
    resume_score: float = 0.0
    coding_score: float = 0.0
    interview_score: float = 0.0
    projects_certifications_score: float = 0.0
    
    # Skill Gap Context (Aggregated)
    total_high_priority_gaps: int = 0
    total_competency_gaps: int = 0
    total_optional_gaps: int = 0
    
    # Context of the specific skill/action being recommended
    target_skill_required_level: Optional[float] = None
    target_skill_student_level: Optional[float] = None
    target_skill_gap_magnitude: Optional[float] = None
    target_skill_gap_priority: Optional[float] = None
    
    # Student Evidence Context
    num_relevant_projects: int = 0
    has_relevant_certification: bool = False
    
    # Experience Level (Derived from grad year or resume)
    years_experience_inferred: float = 0.0

class RecommendationSample(BaseModel):
    """
    Represents a single training sample for the ranking model.
    A tuple of (Student State, Candidate Action) -> Outcome Label.
    """
    sample_id: uuid.UUID = Field(default_factory=uuid.uuid4)
    student_id: uuid.UUID
    
    features: StudentFeatureVector
    action: CandidateAction
    
    # The target label to predict (e.g., usefulness, priority, click-through, completion)
    # This will be generated via synthetic outcome models or real user feedback
    usefulness_score: float = Field(0.0, description="The label for the ranking model")

class RecommendationRankingResponse(BaseModel):
    """
    The final output schema for the ML engine when suggesting actions.
    """
    student_id: uuid.UUID
    target_role: str
    recommended_actions: List[CandidateAction]
    scores: List[float]
