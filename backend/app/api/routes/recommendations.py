from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.api.dependencies import get_current_user
from app.schemas.recommendation import RecommendationResponse
from app.services.recommendation_ml_service import RecommendationMLService

router = APIRouter()

@router.get("", response_model=RecommendationResponse)
def get_recommendations(
    top_k: int = Query(5, ge=1, le=10, description="Number of recommendations to return"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Returns personalized learning recommendations for the authenticated user,
    ranked by the machine learning engine based on actual Skill Gaps and CRI.
    """
    try:
        response = RecommendationMLService.get_recommendations(
            db=db, 
            user_id=current_user.id,
            top_k=top_k
        )
        
        # Persist generated recommendations and roadmap items to PostgreSQL
        if response and response.recommendations:
            from app.models.recommendation import Recommendation
            from app.models.roadmap_item import RoadmapItem
            
            # Clear previous recommendations for this user
            db.query(Recommendation).filter(Recommendation.user_id == current_user.id).delete()
            for rec in response.recommendations:
                db.add(Recommendation(
                    user_id=current_user.id,
                    skill=rec.skill_name or rec.supporting_gap or "General",
                    priority=rec.priority,
                    recommendation_type=rec.action_type,
                    title=rec.title,
                    description=rec.reason,
                    estimated_hours=float(rec.estimated_effort_hours) if rec.estimated_effort_hours else None,
                    status="active"
                ))
                
            # Clear previous roadmap items for this user
            if response.roadmap:
                db.query(RoadmapItem).filter(RoadmapItem.user_id == current_user.id).delete()
                for step in response.roadmap:
                    db.add(RoadmapItem(
                        user_id=current_user.id,
                        week_number=step.week_start,
                        skill=step.focus_skill or getattr(step, 'theme', 'Core Skills'),
                        activity=f"{step.title}: {step.description}",
                        estimated_hours=20.0,
                        priority="HIGH",
                        status="pending"
                    ))
            db.commit()
            
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
