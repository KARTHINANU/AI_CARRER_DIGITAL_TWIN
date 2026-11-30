import pytest
from app.models.resume import Resume
from app.db.database import get_db

def test_upload_resume_unauthenticated(client, dummy_pdf):
    with open(dummy_pdf, "rb") as f:
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    assert response.status_code == 401

def test_upload_resume_success(client, test_token, dummy_pdf, db_session):
    with open(dummy_pdf, "rb") as f:
        response = client.post(
            "/api/v1/resumes/upload",
            headers={"Authorization": f"Bearer {test_token}"},
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["file_name"] == "test.pdf"
    assert data["status"] == "parsed"
    
    # Verify DB
    resume = db_session.query(Resume).filter(Resume.id == data["id"]).first()
    assert resume is not None
    assert resume.raw_text is not None
    assert "Software Engineer" in resume.raw_text
    assert resume.parsed_data is not None
    assert "Python" in resume.skills
    assert "Java" in resume.skills

def test_upload_resume_not_pdf(client, test_token):
    response = client.post(
        "/api/v1/resumes/upload",
        headers={"Authorization": f"Bearer {test_token}"},
        files={"file": ("test.txt", b"Hello world", "text/plain")}
    )
    assert response.status_code == 415

def test_get_resumes(client, test_token, dummy_pdf):
    # Upload first
    with open(dummy_pdf, "rb") as f:
        client.post(
            "/api/v1/resumes/upload",
            headers={"Authorization": f"Bearer {test_token}"},
            files={"file": ("test.pdf", f, "application/pdf")}
        )
        
    response = client.get(
        "/api/v1/resumes",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["file_name"] == "test.pdf"

def test_get_resume_by_id(client, test_token, dummy_pdf):
    # Upload first
    with open(dummy_pdf, "rb") as f:
        upload_resp = client.post(
            "/api/v1/resumes/upload",
            headers={"Authorization": f"Bearer {test_token}"},
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    
    resume_id = upload_resp.json()["id"]
    
    response = client.get(
        f"/api/v1/resumes/{resume_id}",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 200
    assert response.json()["file_name"] == "test.pdf"

def test_get_resume_not_found(client, test_token):
    import uuid
    response = client.get(
        f"/api/v1/resumes/{uuid.uuid4()}",
        headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == 404
