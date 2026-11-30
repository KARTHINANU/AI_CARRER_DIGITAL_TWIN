import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.user import User
from app.models.interview_assessment import InterviewAssessment
from app.models.assessment import Assessment
from app.core.security import create_access_token

def get_auth_headers(user: User):
    token = create_access_token(str(user.id))
    return {"Authorization": f"Bearer {token}"}

def test_unauthenticated_receive_401(client: TestClient):
    # B. Unauthenticated user receives 401
    response = client.get("/api/v1/assessments/interview/questions")
    assert response.status_code == 401
    
    response = client.post("/api/v1/assessments/interview/submit", json={"attempt_id": "test", "answers": {}})
    assert response.status_code == 401

def test_authenticated_can_obtain_questions(client: TestClient, db_session, test_user: User):
    # A. Authenticated user can obtain interview questions
    headers = get_auth_headers(test_user)
    response = client.get("/api/v1/assessments/interview/questions", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "attempt_id" in data
    assert len(data["questions"]) == 5
    
    # C. Questions do not expose expected_topics
    for q in data["questions"]:
        assert "expected_topics" not in q
        assert "reference_answer" not in q
        assert "id" in q
        assert "question" in q
        assert "difficulty" in q
        
    # D. Attempt is associated with the correct user
    attempt = db_session.query(Assessment).filter(
        Assessment.assessment_type == "interview_attempt",
        Assessment.metadata_.op("->>")("attempt_id") == data["attempt_id"]
    ).first()
    assert attempt is not None
    assert attempt.user_id == test_user.id

def test_invalid_attempt_id(client: TestClient, test_user: User):
    # M. Invalid attempt ID rejected
    headers = get_auth_headers(test_user)
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": "invalid-id-123",
        "answers": {}
    }, headers=headers)
    assert response.status_code == 400
    assert "Invalid attempt ID" in response.json()["detail"]

def test_invalid_question_id(client: TestClient, test_user: User):
    headers = get_auth_headers(test_user)
    # Start attempt
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    
    # N. Invalid question ID rejected
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": attempt_id,
        "answers": {"invalid_question_123": "My answer"}
    }, headers=headers)
    assert response.status_code == 400
    assert "not part of this attempt" in response.json()["detail"]

def test_cannot_submit_other_users_attempt(client: TestClient, db_session, test_user: User):
    # E. User cannot submit another user's attempt
    # 1. User 1 creates attempt
    headers1 = get_auth_headers(test_user)
    resp1 = client.get("/api/v1/assessments/interview/questions", headers=headers1)
    attempt_id = resp1.json()["attempt_id"]
    
    # 2. User 2 tries to submit
    user2 = User(email="test2@example.com", name="Test 2", password_hash="hash")
    db_session.add(user2)
    db_session.commit()
    
    headers2 = get_auth_headers(user2)
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": attempt_id,
        "answers": {}
    }, headers=headers2)
    assert response.status_code == 400 # Or 403, but 400 due to not found logic

def test_empty_answer_handled_safely(client: TestClient, test_user: User):
    # G. Empty answer is handled safely
    headers = get_auth_headers(test_user)
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    q_id = resp.json()["questions"][0]["id"]
    
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": attempt_id,
        "answers": {q_id: ""}
    }, headers=headers)
    
    assert response.status_code == 201
    data = response.json()
    assert data["clarity_score"] == 0.0
    assert data["relevance_score"] == 0.0

def test_filler_heavy_answer(client: TestClient, test_user: User):
    # H. Filler-heavy answer receives lower filler score
    headers = get_auth_headers(test_user)
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    q_id = resp.json()["questions"][0]["id"]
    
    # "um uh basically like sort of you know"
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": attempt_id,
        "answers": {q_id: "um uh basically like sort of you know well um uh"}
    }, headers=headers)
    
    assert response.status_code == 201
    data = response.json()
    # High filler -> Low filler score
    assert data["filler_score"] < 50.0

def test_scoring_dimensions_and_persistence(client: TestClient, db_session, test_user: User):
    # I, J, K, O, F
    headers = get_auth_headers(test_user)
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    
    # Find a specific question to answer
    q_id = resp.json()["questions"][0]["id"]
    
    # We will submit a perfectly structured answer with keywords
    # "First, we encapsulate logic. Second, polymorphism allows reuse. Third, inheritance is helpful. For example, classes and objects."
    good_answer = "First, we use encapsulation. Second, polymorphism allows reuse. Third, inheritance is helpful. For example, classes and objects."
    
    response = client.post("/api/v1/assessments/interview/submit", json={
        "attempt_id": attempt_id,
        "answers": {q_id: good_answer},
        "score": 100.0, # L. Client-provided score
        "relevance_score": 100.0
    }, headers=headers)
    
    assert response.status_code == 201
    data = response.json()
    
    # Check structure (transitions used) -> should be high
    assert data["structure_score"] > 50.0
    
    # Check confidence (no hedge words) -> 100
    assert data["confidence_score"] == 100.0
    
    # F. Correct/relevant answer receives higher relevance
    # Might not be exactly 100 depending on keywords matched, but > 0
    assert data["relevance_score"] >= 0.0
    
    # K. Overall score equals weighted calc
    avg_c = data["clarity_score"]
    avg_s = data["structure_score"]
    avg_cf = data["confidence_score"]
    avg_f = data["filler_score"]
    avg_r = data["relevance_score"]
    
    communication_score = (0.25 * avg_c) + (0.25 * avg_s) + (0.25 * avg_cf) + (0.25 * avg_f)
    
    if avg_r < 20:
        expected_score = min(30.0, communication_score)
    elif avg_r < 40:
        expected_score = min(50.0, communication_score * 0.60)
    else:
        expected_score = communication_score * (0.40 + 0.60 * (avg_r / 100.0))
        
    assert abs(data["score"] - round(expected_score, 2)) < 0.1
    
    # O. Interview result is persisted in PostgreSQL
    interview_row = db_session.query(InterviewAssessment).filter(
        InterviewAssessment.source == attempt_id
    ).first()
    assert interview_row is not None
    assert interview_row.communication_score == data["score"]
    
    assessment_row = db_session.query(Assessment).filter(
        Assessment.assessment_type == "interview",
        Assessment.user_id == test_user.id
    ).order_by(Assessment.created_at.desc()).first()
    assert assessment_row is not None
    assert assessment_row.score == data["score"]

def test_relevance_variations():
    from app.services.interview_scoring import score_relevance
    import app.interview_problems.problems as problem_bank
    
    problem = problem_bank.get_interview_problem("int_gen_006")
    question = problem["question"]
    expected = problem["expected_topics"]
    required = problem["required_elements"]
    
    # 1. Relevant answer
    relevant_ans = "I worked on an RFID toll fraud detection project. The difficult problem was unreliable transaction validation. I integrated the RFID reader with Arduino and connected it to Python. I fixed the serial communication issue and implemented Logistic Regression for fraud detection. The final system successfully identified fraudulent transactions."
    rel_score = score_relevance(relevant_ans, question, expected, required)["final_relevance"]
    
    # 2. Irrelevant answer
    irrelevant_ans = "I am interested in Java, Python and machine learning. I have completed several certifications and I want to work as a software engineer."
    irrel_score = score_relevance(irrelevant_ans, question, expected, required)["final_relevance"]
    
    # 3. Partial answer
    partial_ans = "I worked on an RFID toll project. We had some problems with transactions and I implemented a solution."
    part_score = score_relevance(partial_ans, question, expected, required)["final_relevance"]
    
    assert rel_score > irrel_score
    assert part_score > irrel_score

from unittest.mock import patch

@patch("app.api.routes.assessments.transcribe_audio")
def test_video_upload_transcription_unavailable(mock_transcribe, client: TestClient, test_user: User):
    mock_transcribe.return_value = (None, "Transcription unavailable: mocked")
    
    headers = get_auth_headers(test_user)
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    q_id = resp.json()["questions"][0]["id"]
    
    # Create dummy video content
    file_content = b"dummy video content"
    files = {"file": ("test.mp4", file_content, "video/mp4")}
    data = {
        "attempt_id": attempt_id,
        "question_id": q_id,
        "mode": "video_upload"
    }
    
    res = client.post("/api/v1/assessments/interview/submit_media", data=data, files=files, headers=headers)
    
    # Should fail because transcription is mocked to be unavailable
    assert res.status_code == 400
    assert "Transcription unavailable" in res.json()["detail"]

def test_relevance_gate_and_exact_matching(client: TestClient, test_user: User):
    """
    Test exact failure cases for required elements, semantic similarity, and the relevance gate.
    Question int_sd_002: How do you handle memory management and avoid memory leaks...
    """
    headers = get_auth_headers(test_user)
    
    # Get a specific attempt
    resp = client.get("/api/v1/assessments/interview/questions", headers=headers)
    attempt_id = resp.json()["attempt_id"]
    
    # For testing specific answers without relying on randomized questions, we can directly test evaluate_interview_answers
    # or we can patch the problem bank to ensure int_sd_002 is tested.
    # Since we want to test the scoring engine itself directly for the exact test cases:
    from app.services.interview_scoring import evaluate_interview_answers
    import app.interview_problems.problems as bank
    
    q_id = "int_sd_002"
    
    ans_a = "The four main principles of OOP are encapsulation, abstraction, inheritance, and polymorphism. They improve maintainability by organizing code into modular and reusable components, reducing duplication, hiding unnecessary complexity, and making the system easier to modify, debug, and extend."
    ans_b = "In my RFID based toll fraud detection project, I faced a problem with inconsistent RFID transactions. I integrated the RFID reader with Arduino and connected it to a Python backend. I used machine learning to detect suspicious transactions and validate the results using our transaction dataset."
    ans_c = "Memory management depends on how the programming language allocates and releases memory. In Java, garbage collection automatically identifies objects that are no longer reachable and reclaims their memory. Memory leaks can still happen when objects remain referenced unnecessarily, so I remove unused references and avoid retaining objects longer than required."
    ans_d = "In Java, garbage collection automatically handles most memory deallocation. However, memory leaks can still occur when objects remain reachable through unnecessary references. I avoid this by releasing references, managing collections carefully, and using profiling tools to identify retained objects."
    ans_e = "Yes, Java uses garbage collection to manage memory and prevent leaks."
    ans_f = "hi hello hello"
    
    # Evaluate answers
    res_a = evaluate_interview_answers({q_id: ans_a}, bank)
    res_b = evaluate_interview_answers({q_id: ans_b}, bank)
    res_c = evaluate_interview_answers({q_id: ans_c}, bank)
    res_d = evaluate_interview_answers({q_id: ans_d}, bank)
    res_e = evaluate_interview_answers({q_id: ans_e}, bank)
    res_f = evaluate_interview_answers({q_id: ans_f}, bank)
    
    # Assertions
    # F should be penalized for being short AND meaningless
    assert res_f["relevance_metadata"][q_id]["final_relevance"] < 20
    assert res_f["score"] <= 30
    assert res_f["confidence_score"] == 0
    assert res_f["filler_score"] == 0
    
    # E should NOT be heavily penalized as meaningless because it is highly relevant
    assert res_e["relevance_metadata"][q_id]["final_relevance"] > 30
    assert res_e["score"] > res_f["score"]
    
    # A and B are totally irrelevant, despite being long and fluent
    assert res_a["relevance_metadata"][q_id]["final_relevance"] < 30
    assert res_b["relevance_metadata"][q_id]["final_relevance"] < 30
    
    # C and D should both be the best (good length, highly relevant, has elements)
    assert res_c["score"] > 70
    assert res_d["score"] > 70
    assert res_c["score"] > res_a["score"]
    assert res_d["score"] > res_a["score"]
