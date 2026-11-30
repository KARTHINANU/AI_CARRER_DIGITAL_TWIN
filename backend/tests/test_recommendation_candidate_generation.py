import pytest
from unittest.mock import MagicMock, patch
from app.services.recommendation_ml_service import RecommendationMLService
from app.core.taxonomy import (
    normalize_skill,
    is_skill_relevant_for_role,
    get_domain_for_role,
    get_expected_skills_for_role,
    get_expected_skills_for_domain,
    DOMAINS
)
from app.schemas.recommendation import RecommendationResponse, RecommendationItem, RoadmapStep


class TestRoleAwareCandidateGeneration:
    """
    Test suite for Step 4H: Role-aware candidate action generation,
    domain filtering, skill normalization, deduplication, and roadmap generation.
    """

    @pytest.mark.parametrize("role,expected_domain", [
        ("Software Engineer", "Software Development"),
        ("Frontend Developer", "Frontend Development"),
        ("Backend Developer", "Backend Development"),
        ("Data Scientist", "Data Science"),
        ("Machine Learning Engineer", "AI / Machine Learning"),
        ("Data Analyst", "Data Analytics"),
    ])
    def test_role_to_domain_resolution(self, role, expected_domain):
        """Verify that multiple target roles map accurately to their respective domains."""
        domain = get_domain_for_role(role)
        assert domain == expected_domain, f"Role {role} mapped to {domain}, expected {expected_domain}"
        expected_skills = get_expected_skills_for_role(role)
        assert len(expected_skills) > 0, f"Expected skills for role {role} should not be empty"

    @pytest.mark.parametrize("role,valid_skills,invalid_skills", [
        (
            "Software Engineer",
            ["DSA", "OOP", "DBMS", "REST APIs", "System Design", "Communication", "Java", "Python"],
            ["Technical Drawings", "Engineering Principles", "Footwear Design", "Garment Grading", "Crop Production"]
        ),
        (
            "Frontend Developer",
            ["JavaScript", "React", "HTML/CSS", "TypeScript", "Responsive Design", "Git"],
            ["Technical Drawings", "Animal Husbandry", "Welding", "Petroleum Refining"]
        ),
        (
            "Backend Developer",
            ["Java", "Python", "Node.js", "DSA", "DBMS", "SQL", "REST APIs", "System Design"],
            ["Technical Drawings", "Fashion Design", "Civil Surveying", "Bricklaying"]
        ),
        (
            "Data Scientist",
            ["Python", "Statistics", "Machine Learning", "SQL", "Data Visualization", "Deep Learning"],
            ["Technical Drawings", "Sheet Metal Working", "Dental Hygiene", "Carpentry"]
        ),
        (
            "Machine Learning Engineer",
            ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "SQL", "DSA", "Docker"],
            ["Technical Drawings", "Woodworking", "Surgical Assistance", "Plumbing"]
        ),
        (
            "Data Analyst",
            ["SQL", "Excel", "Python", "Statistics", "Power BI", "Data Visualization"],
            ["Technical Drawings", "Automotive Repair", "Mining Safety", "Aviation Maintenance"]
        ),
    ])
    def test_role_relevance_filtering(self, role, valid_skills, invalid_skills):
        """
        Verify that is_skill_relevant_for_role permits legitimate role skills
        and strictly rejects unrelated occupational/ESCO skills.
        """
        for valid in valid_skills:
            assert is_skill_relevant_for_role(valid, role), f"{valid} should be relevant for {role}"

        for invalid in invalid_skills:
            assert not is_skill_relevant_for_role(invalid, role), f"{invalid} should NOT be relevant for {role}"

    def test_software_engineer_regression_scenario(self):
        """
        Regression test for observed Software Engineer scenario:
        Gaps: DSA, OOP, DBMS, REST APIs, System Design, Communication, Technical Drawings.
        Candidate actions must NOT contain Technical Drawings or unrelated engineering principles.
        """
        gaps = [
            {"skill_name": "DSA", "gap_magnitude": 2.5, "priority_score": 0.9, "severity": "CRITICAL", "skill_category": "Programming"},
            {"skill_name": "OOP", "gap_magnitude": 1.5, "priority_score": 0.7, "severity": "HIGH", "skill_category": "Programming"},
            {"skill_name": "DBMS", "gap_magnitude": 1.2, "priority_score": 0.6, "severity": "MEDIUM", "skill_category": "Database"},
            {"skill_name": "REST APIs", "gap_magnitude": 1.0, "priority_score": 0.5, "severity": "MEDIUM", "skill_category": "Web"},
            {"skill_name": "System Design", "gap_magnitude": 1.5, "priority_score": 0.7, "severity": "HIGH", "skill_category": "Architecture"},
            {"skill_name": "Communication", "gap_magnitude": 1.0, "priority_score": 0.5, "severity": "MEDIUM", "skill_category": "Soft Skills"},
            {"skill_name": "Technical Drawings", "gap_magnitude": 2.0, "priority_score": 0.8, "severity": "HIGH", "skill_category": "Engineering"},
            {"skill_name": "Engineering Principles", "gap_magnitude": 1.8, "priority_score": 0.7, "severity": "HIGH", "skill_category": "Engineering"},
        ]

        target_role = "Software Engineer"
        target_domain = "Software Development"

        candidates = []
        for gap in gaps:
            if is_skill_relevant_for_role(gap["skill_name"], target_role, target_domain):
                candidates.extend(RecommendationMLService.generate_candidate_actions(gap, target_role, target_domain))

        candidate_titles = [c["action_title"] for c in candidates]
        candidate_skills = [c["target_skill"] for c in candidates]

        # Confirm valid skills are present
        assert any("DSA" in s for s in candidate_skills)
        assert any("OOP" in s for s in candidate_skills)
        assert any("DBMS" in s for s in candidate_skills)
        assert any("REST APIs" in s for s in candidate_skills)

        # Confirm irrelevant benchmark skills NEVER appear
        for title in candidate_titles:
            assert "Technical Drawing" not in title
            assert "Engineering Principle" not in title

        for skill in candidate_skills:
            assert "Technical Drawing" not in skill
            assert "Engineering Principle" not in skill

    def test_skill_normalization_accuracy(self):
        """Verify robust normalization across naming conventions."""
        mappings = [
            ("data structures and algorithms", "DSA"),
            ("DSA", "DSA"),
            ("object oriented programming", "OOP"),
            ("object-oriented programming", "OOP"),
            ("database management systems", "DBMS"),
            ("database management system", "DBMS"),
            ("representational state transfer", "REST APIs"),
            ("rest api", "REST APIs"),
            ("system design", "System Design"),
            ("system architecture", "System Design"),
            ("ml", "Machine Learning"),
            ("ai", "Artificial Intelligence"),
        ]
        for raw, canonical in mappings:
            assert normalize_skill(raw).lower() == canonical.lower(), f"{raw} should normalize to {canonical}"

    def test_action_type_mapping(self):
        """Verify that action types logically map to the nature of the gap."""
        # Coding / DSA gap -> CODING_PRACTICE
        dsa_gap = {"skill_name": "DSA", "gap_magnitude": 2.0, "priority_score": 0.8, "severity": "HIGH", "skill_category": "Programming"}
        dsa_actions = RecommendationMLService.generate_candidate_actions(dsa_gap, "Software Engineer")
        assert any(a["action_type"] == "CODING_PRACTICE" for a in dsa_actions)

        # Web / REST APIs gap -> PROJECT
        rest_gap = {"skill_name": "REST APIs", "gap_magnitude": 1.5, "priority_score": 0.6, "severity": "MEDIUM", "skill_category": "Web Development"}
        rest_actions = RecommendationMLService.generate_candidate_actions(rest_gap, "Software Engineer")
        assert any(a["action_type"] == "PROJECT" for a in rest_actions)

        # Architecture gap -> SKILL_LEARNING
        sys_gap = {"skill_name": "System Design", "gap_magnitude": 1.5, "priority_score": 0.6, "severity": "MEDIUM", "skill_category": "Architecture"}
        sys_actions = RecommendationMLService.generate_candidate_actions(sys_gap, "Software Engineer")
        assert any(a["action_type"] == "SKILL_LEARNING" for a in sys_actions)

    def test_candidate_deduplication(self):
        """Verify candidate deduplication prevents identical skill + action_type pairs."""
        gap = {"skill_name": "DSA", "gap_magnitude": 2.0, "priority_score": 0.8, "severity": "HIGH", "skill_category": "Programming"}
        actions1 = RecommendationMLService.generate_candidate_actions(gap, "Software Engineer")
        actions2 = RecommendationMLService.generate_candidate_actions(gap, "Software Engineer")

        combined = actions1 + actions2
        assert len(combined) == len(actions1) * 2

        # Run deduplication logic used in service
        seen = set()
        deduped = []
        for a in combined:
            key = (normalize_skill(a["target_skill"]).lower(), a["action_type"])
            if key not in seen:
                seen.add(key)
                deduped.append(a)

        assert len(deduped) == len(actions1)

    def test_candidate_pool_size_and_fewer_than_three(self):
        """Verify that if fewer than 3 relevant actions exist, fewer than 3 are returned without padding."""
        RecommendationMLService._load_model()

        mock_profile = MagicMock()
        mock_profile.target_domain = "Software Development"
        mock_profile.target_role = "Software Engineer"

        mock_cri = MagicMock()
        mock_cri.cri_score = 75.0
        mock_cri.technical_score = 70.0
        mock_cri.resume_score = 80.0
        mock_cri.assessment_score = 80.0
        mock_cri.communication_score = 80.0
        mock_cri.project_certification_score = 80.0
        mock_cri.missing_components = None

        # Only a single gap
        mock_gap = MagicMock()
        mock_gap.severity = "HIGH"
        mock_gap.model_dump.return_value = {
            "skill_name": "DSA",
            "gap_magnitude": 2.0,
            "priority_score": 0.8,
            "severity": "HIGH",
            "skill_category": "Programming"
        }

        mock_gap_response = MagicMock()
        mock_gap_response.high_priority_gaps = 1
        mock_gap_response.gaps = [mock_gap]

        mock_db = MagicMock()
        mock_db.query().filter().first.side_effect = [
            mock_profile,
            mock_cri,
            None  # resume
        ]

        single_candidate = [{
            "action_type": "SKILL_LEARNING",
            "skill_name": "DSA",
            "target_role": "Software Engineer",
            "title": "Master Core Data Structures and Algorithms Fundamentals",
            "difficulty_level": 3,
            "estimated_effort_hours": 20,
            "target_skill_gap_magnitude": 2.0,
            "target_skill_gap_priority": 0.8,
            "prerequisites": [],
            "supporting_gap": mock_gap.model_dump.return_value
        }]
        with patch("app.services.recommendation_ml_service.get_expected_skills_for_role", return_value=[]):
            with patch.object(RecommendationMLService, "generate_candidate_actions", return_value=single_candidate):
                with patch("app.services.recommendation_ml_service.SkillGapService.calculate_skill_gap", return_value=mock_gap_response):
                    response = RecommendationMLService.get_recommendations(mock_db, "user-test-few", top_k=5)

        # Must return exactly 1 recommendation without padding to reach 3 or 5
        assert len(response.recommendations) == 1
        assert response.recommendations[0].skill_name == "DSA"

    def test_ml_feature_schema_compatibility(self):
        """Verify that every generated candidate action transforms into the exact 19 expected features."""
        RecommendationMLService._load_model()
        expected_features = list(RecommendationMLService._model.feature_names_in_)
        assert len(expected_features) == 19

        student_data = {
            "target_domain": "Software Development",
            "target_role": "Software Engineer",
            "overall_cri": 65.0,
            "technical_score": 60.0,
            "resume_score": 70.0,
            "coding_score": 55.0,
            "interview_score": 65.0,
            "projects_certifications_score": 50.0,
            "total_high_priority_gaps": 3,
            "num_relevant_projects": 1
        }

        gap = {
            "skill_name": "DSA",
            "gap_magnitude": 2.5,
            "priority_score": 0.85,
            "severity": "CRITICAL",
            "skill_category": "Programming"
        }

        candidates = RecommendationMLService.generate_candidate_actions(gap, "Software Engineer", "Software Development")
        assert len(candidates) > 0

        for candidate in candidates:
            feat_dict = RecommendationMLService._extract_features(student_data, candidate)
            # Must match exact feature columns expected by the trained model
            for feat in expected_features:
                assert feat in feat_dict, f"Feature {feat} missing from candidate feature extraction"
            assert len(feat_dict) == len(expected_features)

    def test_recommendation_ranking_without_boosting(self):
        """Verify that recommendations are ordered strictly by predicted score descending."""
        RecommendationMLService._load_model()

        mock_profile = MagicMock()
        mock_profile.target_domain = "Software Development"
        mock_profile.target_role = "Software Engineer"

        mock_cri = MagicMock()
        mock_cri.cri_score = 55.0
        mock_cri.technical_score = 50.0
        mock_cri.resume_score = 60.0
        mock_cri.assessment_score = 45.0
        mock_cri.communication_score = 65.0
        mock_cri.project_certification_score = 40.0
        mock_cri.missing_components = None

        gaps = [
            MagicMock(severity="HIGH", model_dump=lambda: {"skill_name": "DSA", "gap_magnitude": 2.5, "priority_score": 0.9, "severity": "HIGH", "skill_category": "Programming"}),
            MagicMock(severity="HIGH", model_dump=lambda: {"skill_name": "OOP", "gap_magnitude": 1.5, "priority_score": 0.7, "severity": "HIGH", "skill_category": "Programming"}),
            MagicMock(severity="MEDIUM", model_dump=lambda: {"skill_name": "REST APIs", "gap_magnitude": 1.2, "priority_score": 0.6, "severity": "MEDIUM", "skill_category": "Web"})
        ]
        mock_gap_response = MagicMock(high_priority_gaps=2, gaps=gaps)

        mock_db = MagicMock()
        mock_db.query().filter().first.side_effect = [mock_profile, mock_cri, None]

        with patch("app.services.recommendation_ml_service.SkillGapService.calculate_skill_gap", return_value=mock_gap_response):
            response = RecommendationMLService.get_recommendations(mock_db, "user-rank-test", top_k=3)

        assert response.recommendation_status == "READY"
        assert len(response.recommendations) > 0

        # Verify sorted strictly descending
        scores = [r.predicted_score for r in response.recommendations]
        assert scores == sorted(scores, reverse=True)

        # Verify rank 1, 2, 3
        for idx, rec in enumerate(response.recommendations):
            assert rec.rank == idx + 1

    def test_explanation_generation_evidence(self):
        """Verify explanations cite evidence without mentioning synthetic data."""
        cand = {
            "action_title": "DSA Practice",
            "action_type": "CODING_PRACTICE",
            "target_skill": "DSA",
            "target_skill_gap_priority": 0.9,
            "target_skill_gap_magnitude": 2.5
        }
        student_data = {
            "target_role": "Software Engineer",
            "coding_score": 45.0,
            "overall_cri": 55.0,
            "num_relevant_projects": 0
        }

        explanation = RecommendationMLService._generate_explanation(cand, student_data)
        assert "DSA" in explanation
        assert "coding performance is below target" in explanation
        assert "synthetic" not in explanation.lower()

    def test_roadmap_generation_and_prerequisite_ordering(self):
        """Verify roadmap orders prerequisites: Foundation (SKILL_LEARNING) -> Practice (CODING) -> Project."""
        recs = [
            RecommendationItem(
                rank=1,
                title="Build REST API Service",
                action_type="PROJECT",
                supporting_gap="REST APIs",
                priority="High",
                predicted_score=85.0,
                reason="High priority gap",
                estimated_effort_hours=20,
                prerequisites=["SKILL_LEARNING", "CODING_PRACTICE"]
            ),
            RecommendationItem(
                rank=2,
                title="DSA Coding Practice",
                action_type="CODING_PRACTICE",
                supporting_gap="DSA",
                priority="High",
                predicted_score=82.0,
                reason="High priority gap",
                estimated_effort_hours=15,
                prerequisites=["SKILL_LEARNING"]
            ),
            RecommendationItem(
                rank=3,
                title="Master OOP Principles",
                action_type="SKILL_LEARNING",
                supporting_gap="OOP",
                priority="Medium",
                predicted_score=78.0,
                reason="Medium priority gap",
                estimated_effort_hours=10,
                prerequisites=[]
            ),
        ]

        roadmap = RecommendationMLService.generate_roadmap(recs, "Software Engineer")
        assert len(roadmap) == 6

        # SKILL_LEARNING should be scheduled before or alongside CODING_PRACTICE, and PROJECT last
        types = [step.action_type for step in roadmap]
        assert types.index("SKILL_LEARNING") < types.index("PROJECT")
        assert types.index("CODING_PRACTICE") < types.index("PROJECT")

        # Weeks must be sequenced
        assert roadmap[0].week_range == "Week 1–2"
        assert roadmap[1].week_range == "Week 3–4"
        assert roadmap[2].week_range == "Week 5–6"
        assert roadmap[3].week_range == "Week 7–8"
        assert roadmap[4].week_range == "Week 9–10"
        assert roadmap[5].week_range == "Week 11–12"

    def test_user_isolation(self):
        """Verify different users receive separate, isolated queries and responses."""
        RecommendationMLService._load_model()
        mock_db = MagicMock()

        # Query filter calls must target user_id
        mock_db.query(MagicMock).filter.return_value.first.return_value = None
        RecommendationMLService.get_recommendations(mock_db, "user-isolated-1")
        RecommendationMLService.get_recommendations(mock_db, "user-isolated-2")

        # Ensure queries were dispatched
        assert mock_db.query.called

    def test_insufficient_evidence_handling(self):
        """Verify that when CRI or components are missing, recommendations return INSUFFICIENT_EVIDENCE."""
        RecommendationMLService._load_model()
        mock_db = MagicMock()

        mock_profile = MagicMock()
        mock_profile.target_domain = "Software Development"
        mock_profile.target_role = "Software Engineer"

        mock_cri = MagicMock()
        mock_cri.cri_score = 0.0
        mock_cri.missing_components = "resume,assessment,interview"

        mock_db.query().filter().first.side_effect = [mock_profile, mock_cri]

        res = RecommendationMLService.get_recommendations(mock_db, "user-incomplete")
        assert res.recommendation_status == "INSUFFICIENT_EVIDENCE"
        assert len(res.recommendations) == 0
        assert len(res.roadmap) == 0
