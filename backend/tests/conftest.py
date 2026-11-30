import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
import uuid

from app.main import app
from app.db.database import get_db, engine
from app.models.user import User
from app.core.security import get_password_hash

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    del app.dependency_overrides[get_db]

@pytest.fixture(scope="function")
def test_user(db_session):
    user = User(
        email="testuser@example.com",
        name="Test User",
        password_hash=get_password_hash("testpassword"),
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture(scope="function")
def test_token(client, test_user):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "testuser@example.com", "password": "testpassword"}
    )
    return response.json()["access_token"]

@pytest.fixture(scope="session")
def dummy_pdf():
    import pymupdf
    import os
    import tempfile
    
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(pymupdf.Point(50, 50), "John Doe\nSoftware Engineer\nSkills: Python, Java\nEducation: B.Tech")
    
    fd, path = tempfile.mkstemp(suffix=".pdf")
    os.close(fd)
    doc.save(path)
    doc.close()
    
    yield path
    
    os.remove(path)
