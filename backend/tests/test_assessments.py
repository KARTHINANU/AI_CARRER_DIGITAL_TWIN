import pytest
from unittest.mock import patch

def test_code_run_unauthorized(client):
    response = client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "print('test')"
    })
    assert response.status_code == 401

def test_code_run_empty_code(client, test_token):
    response = client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "   "
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()

def test_code_run_invalid_problem(client, test_token):
    response = client.post("/api/v1/assessments/code/run", json={
        "problem_id": "999",
        "language": "python",
        "source_code": "print('test')"
    }, headers={"Authorization": f"Bearer {test_token}"})
    assert response.status_code == 400
    assert "invalid problem id" in response.json()["detail"].lower()

@patch("app.api.routes.assessments.judge0_service.submit_code")
def test_code_run_success(mock_submit, client, test_token):
    mock_submit.return_value = "mock_token_123"
    
    response = client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "def two_sum(nums, target):\n    pass"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    assert response.status_code == 201
    assert response.json()["submission_token"] == "mock_token_123"
    assert response.json()["status"] == "queued"
    assert mock_submit.call_args[1]["language"] == "python"
    assert "def two_sum" in mock_submit.call_args[1]["source_code"]
    assert "__run_cdt_tests" in mock_submit.call_args[1]["source_code"]

@patch("app.api.routes.assessments.judge0_service.get_submission")
def test_code_result_unauthorized(mock_get, client):
    response = client.get("/api/v1/assessments/code/result/mock_token_123")
    assert response.status_code == 401

@patch("app.api.routes.assessments.judge0_service.get_submission")
def test_code_result_not_found_or_forbidden(mock_get, client, test_token):
    response = client.get("/api/v1/assessments/code/result/invalid_token", headers={"Authorization": f"Bearer {test_token}"})
    assert response.status_code == 403

@patch("app.api.routes.assessments.uuid.uuid4")
@patch("app.api.routes.assessments.judge0_service.get_submission")
@patch("app.api.routes.assessments.judge0_service.submit_code")
def test_code_result_correct_solution(mock_submit, mock_get, mock_uuid, client, test_token):
    mock_uuid.return_value.hex = "test_uuid"
    mock_submit.return_value = "mock_token_correct"
    mock_get.return_value = {
        "submission_token": "mock_token_correct",
        "status_id": 3,
        "status": "Accepted",
        "stdout": "__test_uuid__{" + '"passed": true, "tests_total": 5, "tests_passed": 5, "score": 100' + "}",
        "stderr": None,
        "compile_output": None,
        "time": "0.1",
        "memory": 1024,
        "language": "python"
    }
    
    client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "valid code"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    response = client.get("/api/v1/assessments/code/result/mock_token_correct", headers={"Authorization": f"Bearer {test_token}"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["status_id"] == 3
    assert data["status"] == "Accepted"
    assert data["passed"] is True
    assert data["score"] == 100
    assert data["tests_passed"] == 5

@patch("app.api.routes.assessments.uuid.uuid4")
@patch("app.api.routes.assessments.judge0_service.get_submission")
@patch("app.api.routes.assessments.judge0_service.submit_code")
def test_code_result_wrong_answer(mock_submit, mock_get, mock_uuid, client, test_token):
    mock_uuid.return_value.hex = "test_uuid"
    mock_submit.return_value = "mock_token_wrong"
    mock_get.return_value = {
        "submission_token": "mock_token_wrong",
        "status_id": 3, # Judge0 says code ran successfully
        "status": "Accepted",
        "stdout": "some output\n__test_uuid__{" + '"passed": false, "tests_total": 5, "tests_passed": 2, "score": 40' + "}",
        "stderr": None,
        "compile_output": None,
        "time": "0.1",
        "memory": 1024,
        "language": "python"
    }
    
    client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "return [0, 1]"
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    response = client.get("/api/v1/assessments/code/result/mock_token_wrong", headers={"Authorization": f"Bearer {test_token}"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["status_id"] == 4 # Overridden to Wrong Answer!
    assert data["status"] == "Wrong Answer"
    assert data["passed"] is False
    assert data["score"] == 40
    assert data["tests_passed"] == 2
    assert data["stdout"] == "some output" # Ensure marker is stripped

@patch("app.api.routes.assessments.judge0_service.get_submission")
@patch("app.api.routes.assessments.judge0_service.submit_code")
def test_code_result_compile_error(mock_submit, mock_get, client, test_token):
    mock_submit.return_value = "mock_token_compile_err"
    mock_get.return_value = {
        "submission_token": "mock_token_compile_err",
        "status_id": 6,
        "status": "Compilation Error",
        "stdout": None,
        "stderr": None,
        "compile_output": "Syntax error",
        "time": None,
        "memory": None,
        "language": "python"
    }
    
    client.post("/api/v1/assessments/code/run", json={
        "problem_id": "0",
        "language": "python",
        "source_code": "invalid syntax..."
    }, headers={"Authorization": f"Bearer {test_token}"})
    
    response = client.get("/api/v1/assessments/code/result/mock_token_compile_err", headers={"Authorization": f"Bearer {test_token}"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["status_id"] == 6
    assert data["status"] == "Compilation Error"
    assert data["passed"] is False
    assert data["score"] == 0

def test_judge0_service_unsupported_language():
    import pytest
    from app.services import judge0_service
    from fastapi import HTTPException
    
    with pytest.raises(HTTPException) as excinfo:
        import asyncio
        asyncio.run(judge0_service.submit_code("cobol", "hello"))
    assert excinfo.value.status_code == 400
