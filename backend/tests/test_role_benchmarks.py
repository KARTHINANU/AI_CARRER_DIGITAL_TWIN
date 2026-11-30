import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.role_skill_benchmark import RoleSkillBenchmark
from app.schemas.role_skill_benchmark import RoleSkillBenchmarkCreate
from app.services.role_benchmark_service import RoleBenchmarkService

def test_create_benchmark(db_session: Session):
    benchmark_in = RoleSkillBenchmarkCreate(
        domain="IT",
        role="Software Engineer",
        skill_name="Python",
        skill_category="Programming",
        required_level=4.0,
        importance_weight=0.9,
        source="O*NET",
        source_version="27.3"
    )
    benchmark = RoleBenchmarkService.create_benchmark(db_session, benchmark_in)
    
    assert benchmark.id is not None
    assert benchmark.role == "Software Engineer"
    assert benchmark.skill_name == "Python"
    assert benchmark.required_level == 4.0

def test_duplicate_prevention(db_session: Session):
    benchmark_in = RoleSkillBenchmarkCreate(
        domain="IT",
        role="Backend Developer",
        skill_name="PostgreSQL",
        skill_category="Database",
        required_level=3.5,
        importance_weight=0.8,
        source="ESCO",
        source_version="v1.1"
    )
    # Create first time
    RoleBenchmarkService.create_benchmark(db_session, benchmark_in)
    
    # Attempt second time, should raise HTTP 400 due to IntegrityError wrapper in service
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc_info:
        RoleBenchmarkService.create_benchmark(db_session, benchmark_in)
    
    assert exc_info.value.status_code == 400
    assert "already exists" in exc_info.value.detail

def test_required_level_validation(db_session: Session):
    with pytest.raises(ValueError):
        RoleBenchmarkService.validate_levels(6.0, 0.5)
    with pytest.raises(ValueError):
        RoleBenchmarkService.validate_levels(-1.0, 0.5)

def test_importance_weight_validation(db_session: Session):
    with pytest.raises(ValueError):
        RoleBenchmarkService.validate_levels(3.0, 1.5)
    with pytest.raises(ValueError):
        RoleBenchmarkService.validate_levels(3.0, -0.1)

def test_role_filtering(client: TestClient, db_session: Session, test_token: str):
    headers = {"Authorization": f"Bearer {test_token}"}
    
    # Create benchmarks
    RoleBenchmarkService.create_benchmark(db_session, RoleSkillBenchmarkCreate(
        domain="IT", role="Data Analyst", skill_name="SQL", skill_category="DB",
        required_level=3, importance_weight=0.7, source="TEST", source_version="1"
    ))
    RoleBenchmarkService.create_benchmark(db_session, RoleSkillBenchmarkCreate(
        domain="IT", role="Data Analyst", skill_name="Python", skill_category="Programming",
        required_level=4, importance_weight=0.8, source="TEST", source_version="1"
    ))
    
    response = client.get("/api/v1/benchmarks/Data Analyst", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 2
    skills = [item["skill_name"] for item in data["items"]]
    assert "SQL" in skills
    assert "Python" in skills

def test_domain_and_role_filtering(client: TestClient, db_session: Session, test_token: str):
    headers = {"Authorization": f"Bearer {test_token}"}
    
    # Create benchmarks
    RoleBenchmarkService.create_benchmark(db_session, RoleSkillBenchmarkCreate(
        domain="Finance", role="Quant", skill_name="Math", skill_category="Core",
        required_level=5, importance_weight=1.0, source="TEST", source_version="1"
    ))
    
    response = client.get("/api/v1/benchmarks?domain=Finance&role=Quant", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["role"] == "Quant"

def test_skill_lookup(client: TestClient, db_session: Session, test_token: str):
    headers = {"Authorization": f"Bearer {test_token}"}
    
    RoleBenchmarkService.create_benchmark(db_session, RoleSkillBenchmarkCreate(
        domain="IT", role="DevOps", skill_name="Docker", skill_category="Tools",
        required_level=4, importance_weight=0.9, source="TEST", source_version="1"
    ))
    
    response = client.get("/api/v1/benchmarks/DevOps/Docker", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["skill_name"] == "Docker"
    assert data["role"] == "DevOps"

def test_empty_benchmark_handling(client: TestClient, test_token: str):
    headers = {"Authorization": f"Bearer {test_token}"}
    
    response = client.get("/api/v1/benchmarks/UnknownRole", headers=headers)
    assert response.status_code == 200
    assert response.json()["total"] == 0

    response = client.get("/api/v1/benchmarks/UnknownRole/UnknownSkill", headers=headers)
    assert response.status_code == 404

def test_auth_protection(client: TestClient):
    response = client.get("/api/v1/benchmarks/Software Engineer")
    assert response.status_code == 401
