import uuid
from datetime import datetime, timezone
from app.db.database import SessionLocal
from app.models.resume import Resume
from app.models.project import Project
from app.models.certification import Certification
from app.models.resume_evaluation import ResumeEvaluation
from app.models.cri_expert_response import CRIExpertResponse
from app.models.recommendation import Recommendation
from app.models.roadmap_item import RoadmapItem
from app.models.user import User

db = SessionLocal()
try:
    # 1. Backfill projects and certifications from existing parsed resumes
    resumes = db.query(Resume).filter(Resume.parsed_data.isnot(None)).all()
    print(f"Found {len(resumes)} resumes with parsed data")
    
    users_with_resumes = set(r.user_id for r in resumes)
    for r in resumes:
        feats = r.parsed_data or {}
        # Projects
        for p in feats.get("projects", []):
            proj = Project(
                user_id=r.user_id,
                title=p.get("name") or "Extracted Project",
                description=p.get("description") or "",
                technologies={"techs": p.get("technologies", [])},
                project_type="Academic/Personal",
                status="completed"
            )
            db.add(proj)
        # Certifications
        for c in feats.get("certifications", []):
            cert = Certification(
                user_id=r.user_id,
                name=c.get("name") or "Extracted Certification",
                issuer=c.get("issuer")
            )
            db.add(cert)
            
    # 2. Seed peer resume evaluations for existing resumes
    all_users = db.query(User).all()
    if len(all_users) >= 2 and resumes:
        existing_evals = db.query(ResumeEvaluation).count()
        if existing_evals == 0:
            for r in resumes[:10]:
                other_user = next((u for u in all_users if u.id != r.user_id), None)
                if other_user:
                    db.add(ResumeEvaluation(
                        resume_id=r.id,
                        evaluator_id=other_user.id,
                        resume_quality_score=float(r.ml_resume_score or 75.0),
                        evaluator_role="Senior Peer Reviewer",
                        comments="Well formatted resume with good project descriptions."
                    ))

    # 3. Seed CRI expert responses (benchmarking data from experts)
    existing_experts = db.query(CRIExpertResponse).count()
    if existing_experts == 0:
        experts_data = [
            ("Industry Engineering Manager", "10+ years", 85.0, 80.0, 90.0, 85.0, 80.0, 85.0, "Practical problem solving and technical mastery are crucial."),
            ("Senior Tech Recruiter", "7 years", 75.0, 95.0, 70.0, 90.0, 85.0, 83.0, "Strong resume clarity and communication get candidates hired."),
            ("Principal Architect", "15+ years", 95.0, 75.0, 90.0, 80.0, 90.0, 88.0, "Hands-on projects and system design proficiency weigh heavily.")
        ]
        for role, exp, tech, res, cod, comm, proj, coll, notes in experts_data:
            db.add(CRIExpertResponse(
                respondent_role=role,
                experience_level=exp,
                technical_skill_rating=tech,
                resume_quality_rating=res,
                coding_rating=cod,
                interview_communication_rating=comm,
                projects_certification_rating=proj,
                collective_measure_rating=coll,
                other_factors=notes
            ))

    db.commit()
    print("Database sync completed successfully.")
finally:
    db.close()
