import uuid
from typing import Annotated
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.db.database import get_db
from app.models.resume import Resume
from app.models.resume_evaluation import ResumeEvaluation
from app.models.user import User
from app.api.dependencies import get_current_user

router = APIRouter()

class ResumeEvaluationCreate(BaseModel):
    resume_quality_score: float = Field(..., ge=0.0, le=100.0)
    evaluator_role: str = Field(..., min_length=1)
    comments: str | None = None

class ResumeEvaluationResponse(BaseModel):
    id: uuid.UUID
    resume_id: uuid.UUID
    resume_quality_score: float
    evaluator_role: str
    comments: str | None
    created_at: datetime
    
    class Config:
        from_attributes = True

@router.post("/{resume_id}/evaluation", response_model=ResumeEvaluationResponse, status_code=status.HTTP_201_CREATED)
def create_resume_evaluation(
    resume_id: uuid.UUID,
    eval_in: ResumeEvaluationCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")
        
    # Strict rule: owner cannot evaluate their own resume
    if resume.user_id == current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot evaluate your own resume")
        
    evaluation = ResumeEvaluation(
        id=uuid.uuid4(),
        resume_id=resume.id,
        evaluator_id=current_user.id,
        resume_quality_score=eval_in.resume_quality_score,
        evaluator_role=eval_in.evaluator_role,
        comments=eval_in.comments,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    
    return evaluation
