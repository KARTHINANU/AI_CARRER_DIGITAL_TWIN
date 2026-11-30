import os
import sys
from pathlib import Path
import json

base_dir = Path(__file__).parent.parent
sys.path.append(str(base_dir))

from app.db.database import SessionLocal
from app.models.user import User
from app.models.profile import Profile
from app.models.cri_result import CRIResult
from app.models.resume import Resume
from app.models.assessment import Assessment
from app.models.interview_assessment import InterviewAssessment

def test_cri_calc():
    db = SessionLocal()
    try:
        # Create a dummy user
        import uuid
        random_email = f"cri_test_{uuid.uuid4().hex[:6]}@example.com"
        user = User(name="test", email=random_email, password_hash="pw", is_active=True)
        db.add(user)
        db.commit()
        
        # Add profile
        profile = Profile(user_id=user.id, target_domain="Software Development", target_role="Software Engineer")
        db.add(profile)
        
        # Add resume
        resume = Resume(
            user_id=user.id,
            file_name="test.pdf",
            parsed_data={
                "skills": ["Python", "Java", "SQL"],
                "projects": [
                    {"technologies": ["React", "Django", "DSA"]}
                ],
                "certifications": [],
                "experience": []
            }
        )
        db.add(resume)
        
        # Add assessment
        assessment = Assessment(
            user_id=user.id,
            assessment_type="coding",
            target_role="Software Engineer",
            percentage=85.0
        )
        db.add(assessment)
        
        # Add interview
        interview = InterviewAssessment(
            user_id=user.id,
            communication_score=75.5
        )
        db.add(interview)
        
        db.commit()
        
        from fastapi.testclient import TestClient
        from app.main import app
        from app.core.security import create_access_token
        
        client = TestClient(app)
        token = create_access_token(subject=str(user.id))
        
        response = client.get("/api/v1/cri", headers={"Authorization": f"Bearer {token}"})
        print(json.dumps(response.json(), indent=2))
        
    finally:
        db.close()

if __name__ == '__main__':
    test_cri_calc()
