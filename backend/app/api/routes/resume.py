import os
import uuid
import shutil
from typing import Annotated
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.resume import Resume
from app.models.user import User
from app.schemas.resume import ResumeResponse
from app.api.dependencies import get_current_user
from app.core.config import settings
from app.services.resume_parser import extract_text_from_pdf
from app.services.resume_features import extract_features

router = APIRouter()

def get_storage_path(user_id: uuid.UUID) -> Path:
    # Ensure base storage dir exists
    base_storage = Path(__file__).parent.parent.parent / "storage" / "resumes" / str(user_id)
    base_storage.mkdir(parents=True, exist_ok=True)
    return base_storage

@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
def upload_resume(
    file: UploadFile = File(...),
    current_user: Annotated[User, Depends(get_current_user)] = None,
    db: Session = Depends(get_db)
):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
        
    if file.content_type != "application/pdf" or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail="Only PDF files are supported")
        
    # Check file size by seeking (File size limit enforced via dependency or here)
    # Simplest way is to check size during save or by reading content length
    file.file.seek(0, os.SEEK_END)
    file_size = file.file.tell()
    file.file.seek(0)
    
    if file_size > settings.max_resume_size_mb * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=f"File exceeds maximum size of {settings.max_resume_size_mb}MB")
        
    storage_dir = get_storage_path(current_user.id)
    safe_filename = f"{uuid.uuid4()}.pdf"
    file_path = storage_dir / safe_filename
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    cycle = profile.assessment_cycle if profile else 1
    
    # Create DB record initially
    resume = Resume(
        id=uuid.uuid4(),
        user_id=current_user.id,
        file_path=str(file_path),
        file_name=file.filename,
        uploaded_at=datetime.now(timezone.utc),
        assessment_cycle=cycle
    )
    
    db.add(resume)
    db.commit()
    
    # Process PDF
    try:
        raw_text = extract_text_from_pdf(str(file_path))
        resume.raw_text = raw_text
        
        features = extract_features(raw_text)
        resume.parsed_data = features
        resume.skills = features.get("skills", [])
        
        # Calculate R
        from app.services.resume_quality_adapter import calculate_rule_based_quality_with_breakdown
        r_score, r_breakdown = calculate_rule_based_quality_with_breakdown(features)
        resume.ml_resume_score = float(r_score)
        
        # Calculate P
        from app.services.project_relevance_adapter import calculate_project_cert_relevance_with_breakdown
        from app.models.profile import Profile
        from app.core.taxonomy import DOMAINS
        profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        p_score = None
        p_breakdown = []
        if profile and profile.target_domain and profile.target_domain in DOMAINS:
            domain_data = DOMAINS[profile.target_domain]
            p_score, p_breakdown = calculate_project_cert_relevance_with_breakdown(
                domain_data,
                features.get("projects", []),
                features.get("certifications", [])
            )
        # Sync projects and certifications to respective database tables
        from app.models.project import Project
        from app.models.certification import Certification
        
        # Clear existing projects & certifications for current user before re-adding
        db.query(Project).filter(Project.user_id == current_user.id).delete()
        for proj in features.get("projects", []):
            db.add(Project(
                user_id=current_user.id,
                title=proj.get("name") or "Project",
                description=proj.get("description") or "",
                technologies={"techs": proj.get("technologies", [])},
                project_type="Academic/Personal",
                status="completed"
            ))
            
        db.query(Certification).filter(Certification.user_id == current_user.id).delete()
        for cert in features.get("certifications", []):
            db.add(Certification(
                user_id=current_user.id,
                name=cert.get("name") or "Certification",
                issuer=cert.get("issuer")
            ))
    except Exception as e:
        p_score = None
        r_breakdown = []
        p_breakdown = []
        pass
        
    db.commit()
    db.refresh(resume)
    
    return {
        "id": resume.id,
        "file_name": resume.file_name,
        "uploaded_at": resume.uploaded_at,
        "status": "parsed" if resume.raw_text else "parse_failed",
        "ml_resume_score": resume.ml_resume_score,
        "p_score": float(p_score) if p_score is not None else None,
        "r_breakdown": r_breakdown,
        "p_breakdown": p_breakdown,
        "model_version": resume.model_version,
        "parsed_data": getattr(resume, "parsed_data", None),
        "raw_text": getattr(resume, "raw_text", None)
    }

@router.get("", response_model=list[ResumeResponse])
def get_resumes(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    
    from app.services.resume_quality_adapter import calculate_rule_based_quality_with_breakdown
    from app.services.project_relevance_adapter import calculate_project_cert_relevance_with_breakdown
    from app.models.profile import Profile
    from app.core.taxonomy import DOMAINS
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    results = []
    for r in resumes:
        r_breakdown = []
        p_breakdown = []
        p_score = None
        if getattr(r, 'parsed_data', None):
            features = r.parsed_data
            _, r_breakdown = calculate_rule_based_quality_with_breakdown(features)
            if profile and profile.target_domain and profile.target_domain in DOMAINS:
                domain_data = DOMAINS[profile.target_domain]
                p_score, p_breakdown = calculate_project_cert_relevance_with_breakdown(
                    domain_data,
                    features.get('projects', []),
                    features.get('certifications', [])
                )
                
        results.append({
            "id": r.id,
            "file_name": r.file_name,
            "uploaded_at": r.uploaded_at,
            "status": "parsed" if getattr(r, "raw_text", None) else "parse_failed",
            "ml_resume_score": r.ml_resume_score,
            "p_score": float(p_score) if p_score is not None else None,
            "r_breakdown": r_breakdown,
            "p_breakdown": p_breakdown,
            "model_version": r.model_version,
            "parsed_data": getattr(r, "parsed_data", None),
            "raw_text": getattr(r, "raw_text", None)
        })
    return results

@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: uuid.UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    
    if not resume or resume.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")
        
    from app.services.resume_quality_adapter import calculate_rule_based_quality_with_breakdown
    from app.services.project_relevance_adapter import calculate_project_cert_relevance_with_breakdown
    from app.models.profile import Profile
    from app.core.taxonomy import DOMAINS
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    r_breakdown = []
    p_breakdown = []
    p_score = None
    if getattr(resume, 'parsed_data', None):
        features = resume.parsed_data
        _, r_breakdown = calculate_rule_based_quality_with_breakdown(features)
        if profile and profile.target_domain and profile.target_domain in DOMAINS:
            domain_data = DOMAINS[profile.target_domain]
            p_score, p_breakdown = calculate_project_cert_relevance_with_breakdown(
                domain_data,
                features.get('projects', []),
                features.get('certifications', [])
            )
            
    return {
        "id": resume.id,
        "file_name": resume.file_name,
        "uploaded_at": resume.uploaded_at,
        "status": "parsed" if getattr(resume, "raw_text", None) else "parse_failed",
        "ml_resume_score": resume.ml_resume_score,
        "p_score": float(p_score) if p_score is not None else None,
        "r_breakdown": r_breakdown,
        "p_breakdown": p_breakdown,
        "model_version": resume.model_version,
        "parsed_data": getattr(resume, "parsed_data", None),
        "raw_text": getattr(resume, "raw_text", None)
    }
