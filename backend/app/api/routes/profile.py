from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.profile import Profile
from app.models.user import User
from app.schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse
from app.api.dependencies import get_current_user
from app.core.taxonomy import DOMAINS

router = APIRouter()

@router.get("", response_model=ProfileResponse)
def get_profile(current_user: Annotated[User, Depends(get_current_user)], db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return profile

@router.post("", response_model=ProfileResponse, status_code=status.HTTP_201_CREATED)
def create_profile(
    profile_in: ProfileCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if profile:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Profile already exists")
        
    
    if profile_in.target_domain and profile_in.target_domain not in DOMAINS:
        raise HTTPException(status_code=400, detail="Invalid target domain")
    if profile_in.target_domain and profile_in.target_role:
        domain_roles = DOMAINS[profile_in.target_domain]["roles"]
        if profile_in.target_role not in domain_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role for domain {profile_in.target_domain}")

    profile = Profile(
        user_id=current_user.id,
        **profile_in.model_dump()
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile

@router.put("", response_model=ProfileResponse)
def update_profile(
    profile_in: ProfileUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
        
    
    if profile_in.target_domain and profile_in.target_domain not in DOMAINS:
        raise HTTPException(status_code=400, detail="Invalid target domain")
    if profile_in.target_domain and profile_in.target_role:
        domain_roles = DOMAINS[profile_in.target_domain]["roles"]
        if profile_in.target_role not in domain_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role for domain {profile_in.target_domain}")

    update_data = profile_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)
        
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile

@router.post("/reset-cycle", response_model=ProfileResponse)
def reset_cycle(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
        
    profile.assessment_cycle += 1
    profile.target_domain = None
    profile.target_role = None
    
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile
