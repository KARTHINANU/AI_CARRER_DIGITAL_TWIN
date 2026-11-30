import pytest
import uuid
from app.services.skill_gap_service import SkillGapService
from app.models.role_skill_benchmark import RoleSkillBenchmark
from app.schemas.skill_gap import StudentSkillEvidence

def create_numeric_benchmark(level: float, importance: float = 1.0):
    bm = RoleSkillBenchmark(
        id=uuid.uuid4(),
        domain="IT",
        role="Tester",
        skill_name="Python",
        skill_category="Programming",
        required_level=level,
        importance_weight=importance,
        source="ONET",
        source_version="31.0"
    )
    return bm

def create_categorical_benchmark(relation: str):
    bm = RoleSkillBenchmark(
        id=uuid.uuid4(),
        domain="IT",
        role="Tester",
        skill_name="Docker",
        skill_category="DevOps",
        source_relation_type=relation,
        source="ESCO",
        source_version="1.2.1"
    )
    return bm

def create_evidence(level: float = None, confidence: float = 0.9):
    ev = StudentSkillEvidence(
        skill_name="Test",
        normalized_skill_name="test",
        evidence_sources=["resume"],
        evidence_strength=0.8,
        numeric_level=level,
        confidence=confidence,
        source_details={}
    )
    return ev

def test_numeric_benchmark_sufficient_skill():
    bm = create_numeric_benchmark(3.0)
    ev = create_evidence(3.5)
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, ev)
    
    assert gap_type == "MATCHED"
    assert gap_magnitude == 0.0
    assert severity == "MATCHED"
    assert "meets or exceeds" in expl

def test_numeric_benchmark_insufficient_skill():
    bm = create_numeric_benchmark(4.0)
    ev = create_evidence(2.5)
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, ev)
    
    assert gap_type == "PARTIAL_GAP"
    assert gap_magnitude == 1.5
    assert severity == "MEDIUM"

def test_numeric_benchmark_no_evidence():
    bm = create_numeric_benchmark(4.5)
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, None)
    
    assert gap_type == "NO_STUDENT_EVIDENCE"
    assert gap_magnitude == 4.5
    assert severity == "HIGH"
    assert "no student evidence" in expl

def test_esco_essential_with_evidence():
    bm = create_categorical_benchmark("essential")
    ev = create_evidence(None)
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, ev)
    
    assert gap_type == "MATCHED"
    assert gap_magnitude == 0.0
    assert severity == "MATCHED"

def test_esco_essential_no_evidence():
    bm = create_categorical_benchmark("essential")
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, None)
    
    assert gap_type == "MISSING_REQUIRED_SKILL"
    assert gap_magnitude == 1.0
    assert severity == "HIGH"

def test_esco_optional_no_evidence():
    bm = create_categorical_benchmark("optional")
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, None)
    
    assert gap_type == "OPTIONAL_SKILL_GAP"
    assert gap_magnitude == 0.5
    assert severity == "LOW"

def test_negative_gap_clamping():
    bm = create_numeric_benchmark(2.0)
    ev = create_evidence(4.0)
    
    gap_type, gap_magnitude, severity, expl = SkillGapService._calculate_gap_and_severity(bm, ev)
    
    assert gap_type == "MATCHED"
    assert gap_magnitude == 0.0  # Clamped

def test_severity_classification():
    bm = create_numeric_benchmark(5.0)
    
    # gap 0.5 -> LOW
    _, _, sev1, _ = SkillGapService._calculate_gap_and_severity(bm, create_evidence(4.5))
    assert sev1 == "LOW"
    
    # gap 1.5 -> MEDIUM
    _, _, sev2, _ = SkillGapService._calculate_gap_and_severity(bm, create_evidence(3.5))
    assert sev2 == "MEDIUM"
    
    # gap 2.5 -> HIGH
    _, _, sev3, _ = SkillGapService._calculate_gap_and_severity(bm, create_evidence(2.5))
    assert sev3 == "HIGH"

def test_priority_calculation():
    bm = create_numeric_benchmark(5.0, importance=1.0)
    ev = create_evidence(2.5, confidence=0.9)
    
    # gap = 2.5, gap_comp = 2.5/5.0 = 0.5
    # importance = 1.0
    # evidence_comp = 0.9 (since we have evidence)
    # 1.0 * 0.5 * 0.9 = 0.45
    priority = SkillGapService._calculate_priority(bm, 2.5, "PARTIAL_GAP", ev)
    
    assert round(priority, 2) == 0.45
    
def test_priority_categorical_missing():
    bm = create_categorical_benchmark("essential")
    # gap_type = MISSING_REQUIRED_SKILL -> gap_comp = 1.0
    # importance = 0.8
    # ev = None -> evidence_comp = 1.0 (we are totally confident they don't have it because they gave no evidence)
    # priority = 0.8 * 1.0 * 1.0 = 0.8
    priority = SkillGapService._calculate_priority(bm, 1.0, "MISSING_REQUIRED_SKILL", None)
    assert round(priority, 2) == 0.8
