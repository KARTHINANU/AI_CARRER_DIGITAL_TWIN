import uuid
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.db.database import get_db
from app.models.user import User
from app.models.profile import Profile
from app.models.resume import Resume
from app.models.assessment import Assessment
from app.models.interview_assessment import InterviewAssessment
from app.models.cri_result import CRIResult
from app.models.cri_history import CRIHistory
from app.models.cri_weight_set import CRIWeightSet
from app.api.dependencies import get_current_user
from app.core.taxonomy import DOMAINS

router = APIRouter()

from app.services.resume_quality_adapter import calculate_rule_based_quality
from app.services.project_relevance_adapter import calculate_project_cert_relevance

def calculate_skill_gaps(domain_data: dict, skills: list, projects: list, assessment_scores: dict = None) -> list:
    if not domain_data:
        return []
        
    student_skills = [s.lower() for s in skills] if skills else []
    
    for p in (projects or []):
        techs = p.get('technologies', [])
        for t in techs:
            student_skills.append(t.lower())
            
    student_skills = list(set(student_skills))
    domain_skills = domain_data.get('skills', [])
    
    from app.core.taxonomy import normalize_skill
    scores = assessment_scores or {}
    c_score = scores.get("C")
    t_score = scores.get("T")
    i_score = scores.get("I")
    c_type = scores.get("c_type", "coding")
    
    gaps = []
    for ds_tuple in domain_skills:
        ds_name = ds_tuple[0]
        importance = ds_tuple[1]
        norm_ds = normalize_skill(ds_name).lower()
        
        sub_skills = ds_name.split('/')
        has_skill = False
        for sub in sub_skills:
            if sub.lower().strip() in student_skills:
                has_skill = True
                break
        
        if not has_skill:
            for s in student_skills:
                if s.find(ds_name.lower().split('/')[0]) != -1 or ds_name.lower().find(s) != -1:
                    has_skill = True
                    break
        
        # Verification through Assessments:
        # If candidate demonstrated competence in objective assessments, mark as mastered
        if not has_skill:
            # 1. Coding Assessment passed (>= 60%) -> proves DSA, problem solving, programming
            if c_score is not None and c_score >= 60.0:
                if c_type == "coding":
                    if norm_ds in ["dsa", "java/python", "javascript", "python", "java", "c++", "c#", "node.js"]:
                        has_skill = True
                elif c_type == "sql":
                    if norm_ds in ["sql", "dbms"]:
                        has_skill = True

            # 2. Interview Assessment passed (>= 60%) -> proves Communication & Delivery
            if i_score is not None and i_score >= 60.0:
                if norm_ds in ["communication", "presentation skills"]:
                    has_skill = True

            # 3. Technical Quiz passed (>= 70%) -> proves core domain technical foundation
            if t_score is not None and t_score >= 70.0:
                if norm_ds in ["oop", "dbms", "sql", "git", "rest apis", "statistics", "networking basics"]:
                    has_skill = True
                    
        gaps.append({
            "skill": ds_name,
            "importance": importance,
            "has": has_skill
        })
            
    return gaps

@router.get("", response_model=dict)
def get_cri_score(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile or not profile.target_domain:
        raise HTTPException(status_code=400, detail="Profile with target domain is required to calculate CRI.")
        
    target_domain = profile.target_domain
    target_role = profile.target_role or target_domain
    cycle = profile.assessment_cycle
    
    domain_data = DOMAINS.get(target_domain)
    if not domain_data:
        raise HTTPException(status_code=400, detail=f"Domain {target_domain} not found in taxonomy.")
        
    # Get active weight set
    weight_set = db.query(CRIWeightSet).filter(CRIWeightSet.is_active == True).first()
    if not weight_set:
        raise HTTPException(status_code=500, detail="No active CRI weight set found in database.")
        
    # T, R, P from latest Resume
    latest_resume = db.query(Resume).filter(Resume.user_id == current_user.id, Resume.assessment_cycle == cycle).order_by(desc(Resume.uploaded_at)).first()
    
    T = None
    R = None
    P = None
    gaps = []
    
    skills = []
    projects = []
    certs = []
    if latest_resume and latest_resume.parsed_data:
        parsed = latest_resume.parsed_data
        
        # Extracted info from resume
        skills = parsed.get("skills", [])
        projects = parsed.get("projects", [])
        certs = parsed.get("certifications", [])
        
        # R: Transparent Resume Quality baseline
        R = calculate_rule_based_quality(parsed)
        
        # P: Project & Certification relevance
        P = calculate_project_cert_relevance(domain_data, projects, certs)
        
    # T: Technical/domain knowledge from actual Quiz Assessment
    latest_quiz = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "quiz",
        Assessment.target_role == target_role,
        Assessment.assessment_cycle == cycle
    ).order_by(desc(Assessment.created_at)).first()
    
    if not latest_quiz:
        latest_quiz = db.query(Assessment).filter(
            Assessment.user_id == current_user.id,
            Assessment.assessment_type == "quiz",
            Assessment.assessment_cycle == cycle
        ).order_by(desc(Assessment.created_at)).first()
    
    T = latest_quiz.percentage if latest_quiz and latest_quiz.percentage is not None else None
        
    # C from actual Assessment based on domain
    c_assessment_type = domain_data.get("assessment", "coding")
    if c_assessment_type == "quiz":
        c_types = ["applied_quiz", "coding"]
    elif c_assessment_type == "sql":
        c_types = ["sql"]
    else:
        c_types = ["coding"]
        
    latest_assessment = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type.in_(c_types),
        Assessment.assessment_cycle == cycle
    ).order_by(desc(Assessment.created_at)).first()
    
    # If quiz-based and applied_quiz wasn't explicitly saved separately, fallback to quiz
    if not latest_assessment and c_assessment_type == "quiz":
        latest_assessment = db.query(Assessment).filter(
            Assessment.user_id == current_user.id,
            Assessment.assessment_type == "quiz",
            Assessment.assessment_cycle == cycle
        ).order_by(desc(Assessment.created_at)).first()

    C = latest_assessment.percentage if latest_assessment and latest_assessment.percentage is not None else None
    
    if C is None:
        runs = db.query(Assessment).filter(
            Assessment.user_id == current_user.id,
            Assessment.assessment_type.in_(c_types),
            Assessment.assessment_cycle == cycle,
            Assessment.percentage.isnot(None)
        ).all()
        if runs:
            C = round(sum(r.percentage for r in runs) / len(runs), 2)
    
    # I from InterviewAssessment: Select the BEST communication score in the current cycle (cycles are independent)
    best_interview = db.query(InterviewAssessment).filter(
        InterviewAssessment.user_id == current_user.id,
        InterviewAssessment.assessment_cycle == cycle,
        InterviewAssessment.communication_score.isnot(None)
    ).order_by(desc(InterviewAssessment.communication_score), desc(InterviewAssessment.created_at)).first()
    
    if not best_interview and cycle == 1:
        best_interview = db.query(InterviewAssessment).filter(
            InterviewAssessment.user_id == current_user.id,
            InterviewAssessment.communication_score.isnot(None)
        ).order_by(desc(InterviewAssessment.communication_score), desc(InterviewAssessment.created_at)).first()
        
    I = best_interview.communication_score if best_interview and best_interview.communication_score is not None else None

    # Fallback to Assessment table if not in InterviewAssessment
    best_interview_att = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "interview",
        Assessment.assessment_cycle == cycle,
        Assessment.percentage.isnot(None)
    ).order_by(desc(Assessment.percentage), desc(Assessment.created_at)).first()
    if not best_interview_att and cycle == 1:
        best_interview_att = db.query(Assessment).filter(
            Assessment.user_id == current_user.id,
            Assessment.assessment_type == "interview",
            Assessment.percentage.isnot(None)
        ).order_by(desc(Assessment.percentage), desc(Assessment.created_at)).first()
        
    if best_interview_att and best_interview_att.percentage is not None:
        if I is None or best_interview_att.percentage > I:
            I = best_interview_att.percentage

    # Calculate skill gaps including evidence from all completed assessments
    gaps = calculate_skill_gaps(
        domain_data, skills, projects,
        assessment_scores={"T": T, "C": C, "I": I, "c_type": c_assessment_type}
    )

    # Normalization & Provisional Check
    components = {
        'T': {'value': T, 'weight': weight_set.technical_weight},
        'R': {'value': R, 'weight': weight_set.resume_weight},
        'C': {'value': C, 'weight': weight_set.coding_weight},
        'I': {'value': I, 'weight': weight_set.interview_communication_weight},
        'P': {'value': P, 'weight': weight_set.projects_certification_weight}
    }
    
    available_weight = 0.0
    cri_score = 0.0
    missing_components = []
    
    for key, data in components.items():
        if data['value'] is not None:
            available_weight += data['weight']
        else:
            missing_components.append(key)
            
    is_provisional = len(missing_components) > 0
    
    if available_weight > 0:
        for key, data in components.items():
            if data['value'] is not None:
                # Renormalize weight
                renormalized_weight = data['weight'] / available_weight
                cri_score += data['value'] * renormalized_weight
    else:
        cri_score = 0.0

    status_str = "provisional" if is_provisional else "complete"

    # Save to history & result
    # Overwrite/Update latest result
    cri_result = db.query(CRIResult).filter(CRIResult.user_id == current_user.id).first()
    if not cri_result:
        cri_result = CRIResult(user_id=current_user.id)
        db.add(cri_result)
        
    cri_result.weight_set_id = weight_set.id
    cri_result.technical_score = T if T is not None else 0.0
    cri_result.resume_score = R if R is not None else 0.0
    cri_result.assessment_score = C if C is not None else 0.0
    cri_result.communication_score = I if I is not None else 0.0
    cri_result.project_certification_score = P if P is not None else 0.0
    cri_result.cri_score = cri_score
    cri_result.target_domain = target_domain
    cri_result.target_role = target_role
    cri_result.status = status_str
    cri_result.missing_components = ",".join(missing_components) if missing_components else None
    cri_result.updated_at = datetime.now(timezone.utc)
    
    history_entry = CRIHistory(
        user_id=current_user.id,
        weight_set_id=weight_set.id,
        technical_score=T if T is not None else 0.0,
        resume_score=R if R is not None else 0.0,
        assessment_score=C if C is not None else 0.0,
        communication_score=I if I is not None else 0.0,
        project_certification_score=P if P is not None else 0.0,
        cri_score=cri_score,
        target_domain=target_domain,
        target_role=target_role,
        status=status_str,
        missing_components=",".join(missing_components) if missing_components else None,
        created_at=datetime.now(timezone.utc)
    )
    db.add(history_entry)
    db.commit()
    
    return {
        "status": status_str,
        "cri_score": round(cri_score, 2),
        "components": {
            "T": round(T, 2) if T is not None else None,
            "R": round(R, 2) if R is not None else None,
            "C": round(C, 2) if C is not None else None,
            "I": round(I, 2) if I is not None else None,
            "P": round(P, 2) if P is not None else None
        },
        "missing_components": missing_components,
        "gaps": gaps,
        "weights_used": {
            "T": weight_set.technical_weight,
            "R": weight_set.resume_weight,
            "C": weight_set.coding_weight,
            "I": weight_set.interview_communication_weight,
            "P": weight_set.projects_certification_weight
        },
        "available_weight": available_weight,
        "target_domain": target_domain,
        "target_role": target_role
    }

@router.get("/history")
def get_cri_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history = db.query(CRIHistory).filter(CRIHistory.user_id == current_user.id).order_by(desc(CRIHistory.created_at)).all()
    return [{
        "id": h.id,
        "created_at": h.created_at,
        "cri_score": h.cri_score,
        "technical_score": h.technical_score,
        "resume_score": h.resume_score,
        "assessment_score": h.assessment_score,
        "communication_score": h.communication_score,
        "project_certification_score": h.project_certification_score,
        "target_domain": h.target_domain,
        "target_role": h.target_role,
        "status": h.status
    } for h in history]
