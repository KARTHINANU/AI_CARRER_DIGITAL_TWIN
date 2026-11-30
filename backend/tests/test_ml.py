import pytest
from app.models.resume import Resume
from app.db.database import get_db

def test_resume_evaluation_unauthorized(client, test_token):
    # Try to evaluate a non-existent resume
    import uuid
    response = client.post(
        f"/api/v1/resumes/{uuid.uuid4()}/evaluation",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"resume_quality_score": 85.0, "evaluator_role": "Expert"}
    )
    assert response.status_code == 404

def test_resume_evaluation_owner_rejected(client, test_token, dummy_pdf):
    # Upload resume
    with open(dummy_pdf, "rb") as f:
        upload_resp = client.post(
            "/api/v1/resumes/upload",
            headers={"Authorization": f"Bearer {test_token}"},
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    resume_id = upload_resp.json()["id"]
    
    # Try to evaluate own resume
    response = client.post(
        f"/api/v1/resumes/{resume_id}/evaluation",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"resume_quality_score": 90.0, "evaluator_role": "Self"}
    )
    # The requirement explicitly said to return 403 for owner evaluating own resume
    assert response.status_code == 403

def test_resume_evaluation_invalid_score(client, test_token, dummy_pdf):
    # The score should be 0-100
    import uuid
    response = client.post(
        f"/api/v1/resumes/{uuid.uuid4()}/evaluation",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"resume_quality_score": 105.0, "evaluator_role": "Expert"}
    )
    assert response.status_code == 422
    
    response2 = client.post(
        f"/api/v1/resumes/{uuid.uuid4()}/evaluation",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"resume_quality_score": -5.0, "evaluator_role": "Expert"}
    )
    assert response.status_code == 422

# ML pipeline logic tests
def test_ml_service_no_model():
    from app.services.resume_ml_service import predict_resume_quality
    result = predict_resume_quality({"test": "features"})
    assert result["status"] == "model_not_available"

def test_category_model_artifact_loads():
    from pathlib import Path
    import joblib
    model_path = Path(__file__).parent.parent / 'ml' / 'models' / 'resume_category_model.joblib'
    if model_path.exists():
        model = joblib.load(model_path)
        assert model is not None
        
        # Test prediction
        pred = model.predict(["Experienced Python software engineer with web development skills"])
        assert len(pred) == 1
        assert isinstance(pred[0], str)

