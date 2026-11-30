import pytest
from app.api.routes.cri import calculate_project_cert_relevance
from app.services.resume_quality_adapter import calculate_rule_based_quality
from app.core.taxonomy import DOMAINS
from fastapi.testclient import TestClient

from app.models.profile import Profile
from app.models.resume import Resume
from app.models.assessment import Assessment
from app.models.interview_assessment import InterviewAssessment
from app.models.cri_weight_set import CRIWeightSet

def test_t_comes_from_quiz_and_is_independent_of_resume(client: TestClient, db_session, test_user, test_token):
    # Setup profile
    profile = Profile(user_id=test_user.id, target_domain="AI / Machine Learning", target_role="ML Engineer")
    db_session.add(profile)
    
    # Setup weights
    ws = CRIWeightSet(version="test-1", technical_weight=0.195052, resume_weight=0.191743, coding_weight=0.204833, interview_communication_weight=0.202675, projects_certification_weight=0.205696, is_active=True)
    db_session.add(ws)
    
    # Setup resume with many skills
    resume = Resume(
        user_id=test_user.id, file_name="test.pdf",
        parsed_data={"skills": ["Python", "TensorFlow", "PyTorch"] * 10}
    )
    db_session.add(resume)
    
    # Setup low quiz score
    quiz = Assessment(user_id=test_user.id, assessment_type="quiz", target_role="ML Engineer", percentage=10.0)
    db_session.add(quiz)
    
    # Setup high coding score
    coding = Assessment(user_id=test_user.id, assessment_type="coding", target_role="ML Engineer", percentage=95.0)
    db_session.add(coding)
    
    # Setup interview score
    interview = InterviewAssessment(user_id=test_user.id, communication_score=80.0)
    db_session.add(interview)
    
    db_session.commit()
    
    res = client.get("/api/v1/cri", headers={"Authorization": f"Bearer {test_token}"})
    assert res.status_code == 200
    data = res.json()
    
    # TEST 1 & 2 & 3: T comes from quiz (10.0), not resume skills
    assert data["components"]["T"] == 10.0
    
    # TEST 9: C remains independent from T (95.0)
    assert data["components"]["C"] == 95.0
    
    # TEST 10: I remains independent from T (80.0)
    assert data["components"]["I"] == 80.0
    
    # TEST 11 & 12: Uses active survey-derived weights
    import math
    assert math.isclose(data["weights_used"]["T"], 0.195052, rel_tol=1e-4)
    
    # TEST 14: Target role/domain is included
    assert data["target_domain"] == "AI / Machine Learning"

def test_missing_evidence_is_provisional(client: TestClient, db_session, test_user, test_token):
    # Setup profile
    profile = Profile(user_id=test_user.id, target_domain="AI / Machine Learning", target_role="ML Engineer")
    db_session.add(profile)
    
    # Setup weights
    ws = CRIWeightSet(version="test-2", technical_weight=0.195052, resume_weight=0.191743, coding_weight=0.204833, interview_communication_weight=0.202675, projects_certification_weight=0.205696, is_active=True)
    db_session.add(ws)
    db_session.commit()
    
    res = client.get("/api/v1/cri", headers={"Authorization": f"Bearer {test_token}"})
    assert res.status_code == 200
    data = res.json()
    
    # TEST 13: Missing evidence is handled as provisional, not fabricated
    assert data["status"] == "provisional"
    assert "T" in data["missing_components"]
    assert "R" in data["missing_components"]
    assert "C" in data["missing_components"]
    assert "I" in data["missing_components"]
    assert "P" in data["missing_components"]
    assert data["components"]["T"] is None


def test_r_uses_resume_quality_evaluation():
    # TEST 4: R does NOT increase simply because more skills are extracted.
    # TEST 5: R uses Resume Quality evaluation.
    
    # Empty resume
    r1 = calculate_rule_based_quality({})
    
    # Resume with just 100 skills but no other sections
    r2 = calculate_rule_based_quality({
        "skills": ["Python"] * 100,
        "word_count": 100,
        "line_count": 10,
        "section_presence": {"skills": True}
    })
    
    # Resume with fewer skills but proper sections
    r3 = calculate_rule_based_quality({
        "skills": ["Python"],
        "word_count": 300,
        "line_count": 30,
        "section_presence": {"skills": True, "education": True, "projects": True, "experience": True}
    })
    
    assert r1 == 0.0
    assert r2 < r3  # R does not just count skills

def test_p_gives_higher_relevance_to_role_aligned_projects():
    # TEST 6: P gives higher relevance to role-aligned projects.
    # TEST 7: P gives lower relevance to unrelated projects.
    domain_data = DOMAINS["AI / Machine Learning"]
    
    # Aligned project
    aligned = [{"name": "ML prediction", "description": "built deep learning model", "technologies": ["Python", "TensorFlow"]}]
    p_aligned = calculate_project_cert_relevance(domain_data, aligned, [])
    
    # Unrelated project
    unrelated = [{"name": "HTML website", "description": "built frontend", "technologies": ["HTML", "CSS"]}]
    p_unrelated = calculate_project_cert_relevance(domain_data, unrelated, [])
    
    assert p_aligned > p_unrelated

def test_p_relevant_certifications():
    # TEST 8: Relevant certifications contribute more than unrelated certifications.
    domain_data = DOMAINS["AI / Machine Learning"]
    
    aligned = [{"name": "TensorFlow Developer Certificate"}]
    p_aligned = calculate_project_cert_relevance(domain_data, [], aligned)
    
    unrelated = [{"name": "HTML Developer Certificate"}]
    p_unrelated = calculate_project_cert_relevance(domain_data, [], unrelated)
    
    assert p_aligned > p_unrelated


def test_cri_selects_best_interview_score_per_cycle(client: TestClient, db_session, test_user, test_token):
    # Setup profile in cycle 1
    profile = Profile(user_id=test_user.id, target_domain="Software Development", target_role="Software Engineer", assessment_cycle=1)
    db_session.add(profile)
    
    ws = CRIWeightSet(version="test-2", technical_weight=0.2, resume_weight=0.2, coding_weight=0.2, interview_communication_weight=0.2, projects_certification_weight=0.2, is_active=True)
    db_session.add(ws)
    
    resume = Resume(
        user_id=test_user.id, file_name="test.pdf", assessment_cycle=1,
        parsed_data={"skills": ["Python", "SQL"]}
    )
    db_session.add(resume)
    
    quiz = Assessment(user_id=test_user.id, assessment_type="quiz", target_role="Software Engineer", percentage=80.0, assessment_cycle=1)
    db_session.add(quiz)
    
    coding = Assessment(user_id=test_user.id, assessment_type="coding", target_role="Software Engineer", percentage=90.0, assessment_cycle=1)
    db_session.add(coding)
    
    # Add earlier high interview score, and later lower interview score in cycle 1
    inv1 = InterviewAssessment(user_id=test_user.id, assessment_cycle=1, communication_score=85.0)
    db_session.add(inv1)
    db_session.flush()
    
    inv2 = InterviewAssessment(user_id=test_user.id, assessment_cycle=1, communication_score=20.0)
    db_session.add(inv2)
    db_session.commit()
    
    res = client.get("/api/v1/cri", headers={"Authorization": f"Bearer {test_token}"})
    assert res.status_code == 200
    data = res.json()
    
    # Should pick best interview score (85.0), not latest (20.0)
    assert data["components"]["I"] == 85.0
    
    # Now advance to cycle 2
    profile.assessment_cycle = 2
    # In cycle 2, student only has a 45.0 attempt
    inv3 = InterviewAssessment(user_id=test_user.id, assessment_cycle=2, communication_score=45.0)
    db_session.add(inv3)
    db_session.commit()
    
    res2 = client.get("/api/v1/cri", headers={"Authorization": f"Bearer {test_token}"})
    assert res2.status_code == 200
    data2 = res2.json()
    
    # In cycle 2, it should pick the best within cycle 2 (45.0), completely independent of cycle 1
    assert data2["components"]["I"] == 45.0

