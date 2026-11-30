import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.models.profile import Profile
from app.models.assessment import Assessment
from app.quiz_problems.problems import QUIZ_PROBLEMS

def test_unauthenticated_quiz_questions(client):
    res = client.get("/api/v1/assessments/quiz/questions")
    assert res.status_code == 401

def test_authenticated_quiz_questions(db_session, client, test_token, test_user):
    profile = Profile(user_id=test_user.id, target_domain="Software Development")
    db_session.add(profile)
    db_session.commit()

    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    assert res.status_code == 200
    data = res.json()
    assert len(data["questions"]) == 10
    assert data["target_domain"] == "Software Development"
    
    for q in data["questions"]:
        assert "correct_answer" not in q
        assert "explanation" not in q
        assert "options" in q
        assert len(q["options"]) == 4

def test_different_domain_questions(db_session, client, test_token, test_user):
    profile = db_session.query(Profile).filter_by(user_id=test_user.id).first()
    if not profile:
        profile = Profile(user_id=test_user.id)
        db_session.add(profile)
    profile.target_domain = "Cloud Computing"
    db_session.commit()

    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    data = res.json()
    assert data["target_domain"] == "Cloud Computing"
    for q in data["questions"]:
        prob = next(p for p in QUIZ_PROBLEMS if p["id"] == q["id"])
        assert prob["domain"] in ["Cloud Computing", "DevOps / SRE"]

def test_submit_100_percent(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    qs = res.json()["questions"]
    q_ids = [q["id"] for q in qs]

    answers = {}
    for q in qs:
        prob = next(p for p in QUIZ_PROBLEMS if p["id"] == q["id"])
        answers[q["id"]] = prob["correct_answer"]

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": answers
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert submit_res.status_code == 201
    data = submit_res.json()
    assert data["score"] == 10
    assert data["percentage"] == 100.0

    attempt = db_session.query(Assessment).filter(
        Assessment.user_id == test_user.id,
        Assessment.assessment_type == "quiz"
    ).first()
    assert attempt is not None
    assert attempt.score == 10
    assert attempt.percentage == 100.0

def test_submit_half_percent(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    qs = res.json()["questions"]
    q_ids = [q["id"] for q in qs]

    answers = {}
    for i, q in enumerate(qs):
        prob = next(p for p in QUIZ_PROBLEMS if p["id"] == q["id"])
        if i < 5:
            answers[q["id"]] = prob["correct_answer"]
        else:
            answers[q["id"]] = "wrong_answer_xyz"

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": answers
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert submit_res.status_code == 201
    assert submit_res.json()["score"] == 5
    assert submit_res.json()["percentage"] == 50.0

def test_submit_zero_percent(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    qs = res.json()["questions"]
    q_ids = [q["id"] for q in qs]

    answers = {q["id"]: "wrong" for q in qs}

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": answers
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert submit_res.status_code == 201
    assert submit_res.json()["score"] == 0

def test_invalid_question_id(db_session, client, test_token, test_user):
    client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": ["fake_id_123"],
        "answers": {"fake_id_123": "ans"}
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert submit_res.status_code == 400

def test_duplicate_question_ids(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    q_ids = [q["id"] for q in res.json()["questions"]]
    q_ids[1] = q_ids[0]

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": {}
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert submit_res.status_code == 400

def test_missing_answers_is_fine_but_scores_zero(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    q_ids = [q["id"] for q in res.json()["questions"]]

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": {}
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert submit_res.status_code == 201
    assert submit_res.json()["score"] == 0

def test_client_provided_score_is_ignored(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    q_ids = [q["id"] for q in res.json()["questions"]]

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": {},
        "score": 100,
        "percentage": 100
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert submit_res.status_code == 201
    assert submit_res.json()["score"] == 0

def test_submit_someone_elses_attempt(db_session, client, test_token, test_user):
    res = client.get("/api/v1/assessments/quiz/questions", headers={"Authorization": f"Bearer {test_token}"})
    q_ids = [q["id"] for q in res.json()["questions"]]

    from app.core.security import get_password_hash
    user2 = User(email="user2@test.com", name="User 2", password_hash=get_password_hash("pass"), is_active=True)
    db_session.add(user2)
    db_session.commit()
    
    login_res = client.post("/api/v1/auth/login", data={"username": "user2@test.com", "password": "pass"})
    token2 = login_res.json()["access_token"]

    submit_res = client.post("/api/v1/assessments/quiz/submit", json={
        "question_ids": q_ids,
        "answers": {}
    }, headers={"Authorization": f"Bearer {token2}"})
    assert submit_res.status_code == 400
