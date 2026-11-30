from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from sqlalchemy.exc import IntegrityError
from typing import List, Optional, Dict
from fastapi import HTTPException
from app.models.role_skill_benchmark import RoleSkillBenchmark
from app.schemas.role_skill_benchmark import RoleSkillBenchmarkCreate

class RoleBenchmarkService:
    @staticmethod
    def create_benchmark(db: Session, benchmark_in: RoleSkillBenchmarkCreate) -> RoleSkillBenchmark:
        RoleBenchmarkService.validate_levels(benchmark_in.required_level, benchmark_in.importance_weight)
        benchmark = RoleSkillBenchmark(**benchmark_in.model_dump())
        db.add(benchmark)
        try:
            db.commit()
            db.refresh(benchmark)
            return benchmark
        except IntegrityError as e:
            db.rollback()
            print("IntegrityError:", repr(e))
            raise HTTPException(status_code=400, detail="Benchmark for this role, skill, and source version already exists.")

    @staticmethod
    def validate_levels(required_level: Optional[float], importance_weight: Optional[float]):
        if required_level is not None and not (0 <= required_level <= 5):
            raise ValueError("required_level must be between 0 and 5")
        if importance_weight is not None and not (0 <= importance_weight <= 1):
            raise ValueError("importance_weight must be between 0 and 1")

    @staticmethod
    def get_benchmarks_for_role(db: Session, role: str) -> List[RoleSkillBenchmark]:
        stmt = select(RoleSkillBenchmark).where(RoleSkillBenchmark.role == role)
        result = db.execute(stmt)
        benchmarks = list(result.scalars().all())
        if not benchmarks:
            from app.core.taxonomy import get_expected_skills_for_role, get_domain_for_role, normalize_skill
            domain = get_domain_for_role(role) or "Technology"
            expected = get_expected_skills_for_role(role, domain)
            for skill_name, imp in expected:
                norm = normalize_skill(skill_name)
                benchmarks.append(RoleSkillBenchmark(
                    domain=domain,
                    role=role,
                    skill_name=norm,
                    skill_category="Technical",
                    required_level=float(imp),
                    importance_weight=round(float(imp) / 5.0, 2),
                    source="Curriculum Benchmark",
                    source_version="v1.0",
                    source_relation_type="essential" if imp >= 4 else "optional"
                ))
        return benchmarks

    @staticmethod
    def get_benchmarks_for_domain_and_role(db: Session, domain: str, role: str) -> List[RoleSkillBenchmark]:
        stmt = select(RoleSkillBenchmark).where(
            and_(RoleSkillBenchmark.domain == domain, RoleSkillBenchmark.role == role)
        )
        result = db.execute(stmt)
        benchmarks = list(result.scalars().all())
        if not benchmarks:
            from app.core.taxonomy import get_expected_skills_for_role, get_expected_skills_for_domain, DOMAINS, normalize_skill
            expected = get_expected_skills_for_role(role, domain)
            if not expected and domain in DOMAINS:
                expected = get_expected_skills_for_domain(domain)
            for skill_name, imp in expected:
                norm = normalize_skill(skill_name)
                benchmarks.append(RoleSkillBenchmark(
                    domain=domain,
                    role=role,
                    skill_name=norm,
                    skill_category="Technical",
                    required_level=float(imp),
                    importance_weight=round(float(imp) / 5.0, 2),
                    source="Curriculum Benchmark",
                    source_version="v1.0",
                    source_relation_type="essential" if imp >= 4 else "optional"
                ))
        return benchmarks

    @staticmethod
    def get_benchmark_for_role_and_skill(db: Session, role: str, skill_name: str) -> Optional[RoleSkillBenchmark]:
        stmt = select(RoleSkillBenchmark).where(
            and_(RoleSkillBenchmark.role == role, RoleSkillBenchmark.skill_name == skill_name)
        )
        result = db.execute(stmt)
        return result.scalars().first()

    @staticmethod
    def calculate_weighted_benchmark(db: Session, role: str) -> Dict[str, float]:
        """
        Returns a dictionary mapping skill_name to a weighted benchmark score
        (required_level * importance_weight).
        """
        benchmarks = RoleBenchmarkService.get_benchmarks_for_role(db, role)
        weighted_info = {}
        for b in benchmarks:
            if b.required_level is not None and b.importance_weight is not None:
                weighted_info[b.skill_name] = b.required_level * b.importance_weight
        return weighted_info

