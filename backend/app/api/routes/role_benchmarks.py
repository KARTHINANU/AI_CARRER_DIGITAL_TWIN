from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.db.database import get_db
from app.schemas.role_skill_benchmark import RoleSkillBenchmarkRead, RoleSkillBenchmarkList
from app.services.role_benchmark_service import RoleBenchmarkService
from app.api.dependencies import get_current_user
from app.models.user import User

router = APIRouter(prefix="/benchmarks", tags=["benchmarks"])

@router.get("", response_model=RoleSkillBenchmarkList)
def get_benchmarks(
    domain: str = Query(None, description="Filter by domain"),
    role: str = Query(None, description="Filter by role"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if domain and role:
        benchmarks = RoleBenchmarkService.get_benchmarks_for_domain_and_role(db, domain, role)
    elif role:
        benchmarks = RoleBenchmarkService.get_benchmarks_for_role(db, role)
    else:
        from sqlalchemy import select
        from app.models.role_skill_benchmark import RoleSkillBenchmark
        stmt = select(RoleSkillBenchmark)
        result = db.execute(stmt)
        benchmarks = result.scalars().all()

    return {"items": benchmarks, "total": len(benchmarks)}

@router.get("/{role}", response_model=RoleSkillBenchmarkList)
def get_benchmarks_by_role(
    role: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    benchmarks = RoleBenchmarkService.get_benchmarks_for_role(db, role)
    return {"items": benchmarks, "total": len(benchmarks)}

@router.get("/{role}/{skill_name}", response_model=RoleSkillBenchmarkRead)
def get_benchmark_by_role_and_skill(
    role: str,
    skill_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    benchmark = RoleBenchmarkService.get_benchmark_for_role_and_skill(db, role, skill_name)
    if not benchmark:
        raise HTTPException(status_code=404, detail="Benchmark not found for the given role and skill")
    return benchmark
