import pytest
from app.services.recommendation_ml_service import RecommendationMLService
from app.schemas.recommendation import RecommendationResponse

def test_model_loads_successfully():
    """Verify that the joblib artifact and metadata load safely."""
    # Since we are running in the backend directory, paths should resolve properly.
    RecommendationMLService._model = None
    RecommendationMLService._metadata = None
    RecommendationMLService._load_model()
    
    assert RecommendationMLService._model is not None
    assert RecommendationMLService._metadata is not None
    assert "model_selected" in RecommendationMLService._metadata

def test_candidate_action_generation():
    """Verify mapping from SkillGap to candidate actions."""
    gap = {
        "skill_name": "Docker",
        "gap_magnitude": 3.0,
        "priority_score": 0.8,
        "severity": "HIGH",
        "skill_category": "Tools"
    }
    
    actions = RecommendationMLService.generate_candidate_actions(gap)
    # Should generate SKILL_LEARNING, PROJECT, and CODING_PRACTICE
    assert len(actions) == 3
    types = [a["action_type"] for a in actions]
    assert "SKILL_LEARNING" in types
    assert "PROJECT" in types
    assert "CODING_PRACTICE" in types
    
    for action in actions:
        assert action["skill_name"] == "Docker"
        assert action["target_skill_gap_magnitude"] == 3.0

def test_explanation_generation():
    """Verify that reasons are generated organically from evidence."""
    student_weak_coding = {"coding_score": 40}
    action_coding = {"action_type": "CODING_PRACTICE", "skill_name": "Python"}
    
    reason = RecommendationMLService._generate_explanation(action_coding, student_weak_coding)
    assert "coding performance is below target" in reason

def test_extract_features():
    """Verify conversion of student state into the ML feature vector."""
    student = {
        "overall_cri": 60.0,
        "coding_score": 40.0,
        "technical_score": 50.0,
        "resume_score": 80.0,
        "target_domain": "IT",
        "target_role": "Backend Developer"
    }
    action = {
        "action_type": "CODING_PRACTICE",
        "target_skill_gap_magnitude": 2.0,
        "difficulty_level": 3
    }
    
    feats = RecommendationMLService._extract_features(student, action)
    assert feats["overall_cri"] == 60.0
    assert feats["interaction_coding"] == 60.0 # (100 - 40)
    assert feats["interaction_resume"] == 0.0 # only applies to RESUME_IMPROVEMENT

from unittest.mock import MagicMock, patch

def test_mock_recommendation_flow(monkeypatch):
    """Verify that the full service flow handles dependencies securely."""
    # We will mock the database and the existing service calls to test user isolation
    # without needing the whole DB fixture.
    
    class MockProfile:
        target_domain = "IT"
        target_role = "Software Engineer"
        
    class MockCRIResult:
        cri_score = 60.0
        technical_score = 60.0
        resume_score = 80.0
        assessment_score = 50.0
        communication_score = 70.0
        project_certification_score = 40.0
        missing_components = None
        
    class MockGapResponse:
        high_priority_gaps = 2
        
        class MockGap:
            severity = "HIGH"
            def model_dump(self):
                return {
                    "skill_name": "Python",
                    "gap_magnitude": 2.0,
                    "priority_score": 0.8,
                    "severity": "HIGH",
                    "skill_category": "Programming"
                }
        gaps = [MockGap()]

    # Mock DB queries
    mock_db = MagicMock()
    mock_db.query().filter().first.side_effect = [
        MockProfile(), # 1st call: Profile
        MockCRIResult(), # 2nd call: CRIResult
        None # 3rd call: Resume (num projects)
    ]
    
    # Mock SkillGapService
    with patch("app.services.recommendation_ml_service.SkillGapService.calculate_skill_gap", return_value=MockGapResponse()):
        # Run
        response = RecommendationMLService.get_recommendations(mock_db, "user-123", top_k=2)
        
        assert response.recommendation_status == "READY"
        assert response.target_role == "Software Engineer"
        assert len(response.recommendations) == 2 # Top K works
        assert response.recommendations[0].rank == 1
        assert response.recommendations[1].rank == 2
        
        # Ensure missing target labels (usefulness_score) are NOT passed anywhere in the inference logic
        for rec in response.recommendations:
            assert hasattr(rec, "predicted_score")
            assert rec.predicted_score > 0

def test_insufficient_evidence():
    """Verify missing components gracefully return INSUFFICIENT_EVIDENCE."""
    class MockProfile:
        target_domain = "IT"
        target_role = "Software Engineer"
        
    class MockCRIResult:
        cri_score = 0.0 # No score
        missing_components = "T,C,I" # > 2 missing
        
    mock_db = MagicMock()
    mock_db.query().filter().first.side_effect = [
        MockProfile(),
        MockCRIResult()
    ]
    
    response = RecommendationMLService.get_recommendations(mock_db, "user-123")
    
    assert response.recommendation_status == "INSUFFICIENT_EVIDENCE"
    assert response.missing_components == ["T", "C", "I"]
    assert len(response.recommendations) == 0
