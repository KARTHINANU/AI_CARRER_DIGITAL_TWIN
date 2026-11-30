from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.skill_gap import SkillGapResponse
from app.services.skill_gap_service import SkillGapService
from app.models.user import User
from app.api.dependencies import get_current_user
import uuid

router = APIRouter()

@router.get("", response_model=SkillGapResponse)
def get_skill_gaps(
    target_domain: str = Query(..., description="The target career domain"),
    target_role: str = Query(..., description="The target role within the domain"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get deterministic skill gaps for the authenticated user against a specific target role.
    Extracts student evidence from resumes and assessments and compares against
    the official O*NET / ESCO Role Readiness Benchmarks.
    """
    try:
        response = SkillGapService.calculate_skill_gap(
            db=db, 
            user_id=current_user.id, 
            target_domain=target_domain, 
            target_role=target_role
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
