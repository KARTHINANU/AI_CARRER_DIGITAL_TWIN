import pytest
from app.services.recommendation_baseline_service import RecommendationBaselineService

def test_baseline_deterministic_scoring():
    student_features = {
        "coding_score": 20, # Very low coding score
        "resume_score": 80,
        "overall_cri": 50,
        "technical_score": 50,
        "projects_certifications_score": 50,
        "num_relevant_projects": 2,
    }
    
    action_1 = {
        "action_id": "act_1",
        "action_type": "CODING_PRACTICE",
        "target_skill_gap_priority": 0.8,
        "target_skill_gap_magnitude": 4.0,
        "difficulty_level": 2
    }
    
    action_2 = {
        "action_id": "act_2",
        "action_type": "RESUME_IMPROVEMENT",
        "target_skill_gap_priority": 0.2,
        "target_skill_gap_magnitude": 1.0,
        "difficulty_level": 1
    }
    
    # Calculate
    score_1 = RecommendationBaselineService.calculate_baseline_score(student_features, action_1)
    score_2 = RecommendationBaselineService.calculate_baseline_score(student_features, action_2)
    
    # Assert deterministic structure
    assert "baseline_score" in score_1
    assert "reasons" in score_1
    assert 0.0 <= score_1["baseline_score"] <= 1.0
    
    # Assert role relevance / CRI alignment logic
    # Action 1 (Coding Practice) should score higher for a student with low coding score
    assert score_1["baseline_score"] > score_2["baseline_score"]
    assert any("coding weakness" in r.lower() for r in score_1["reasons"])

def test_baseline_prerequisite_difficulty_penalty():
    student_features = {
        "overall_cri": 20, # Very low overall readiness
    }
    
    action = {
        "action_id": "act_hard",
        "action_type": "SKILL_LEARNING",
        "target_skill_gap_priority": 0.5,
        "target_skill_gap_magnitude": 2.0,
        "difficulty_level": 5 # Maximum difficulty
    }
    
    score = RecommendationBaselineService.calculate_baseline_score(student_features, action)
    
    # Should contain a warning about difficulty because 5/5 > 20/100 + 0.3
    assert any("too advanced" in r.lower() for r in score["reasons"])
    # Score should be penalized
    # Base = 0.5 * 0.4 = 0.2
    # Mag = (2.0/5.0) * 0.2 = 0.08
    # Alignment = 0 (defaults for missing scores)
    # Penalty = -0.3
    # Result should be 0.0
    assert score["baseline_score"] == 0.0

def test_baseline_ranking():
    student = {"coding_score": 90, "resume_score": 10, "overall_cri": 50}
    actions = [
        {"action_id": "coding_act", "action_type": "CODING_PRACTICE", "difficulty_level": 2, "target_skill_gap_priority": 0.5},
        {"action_id": "resume_act", "action_type": "RESUME_IMPROVEMENT", "difficulty_level": 1, "target_skill_gap_priority": 0.9}
    ]
    
    ranked = RecommendationBaselineService.rank_actions(student, actions)
    
    assert len(ranked) == 2
    assert ranked[0]["action_id"] == "resume_act"
    assert ranked[1]["action_id"] == "coding_act"
    assert ranked[0]["ranking"] == 1
    assert ranked[1]["ranking"] == 2
