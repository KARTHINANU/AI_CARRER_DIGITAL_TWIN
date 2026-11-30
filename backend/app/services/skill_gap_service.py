import uuid
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.resume import Resume
from app.models.assessment import Assessment
from app.models.role_skill_benchmark import RoleSkillBenchmark
from app.schemas.skill_gap import SkillGap, SkillGapResponse, StudentSkillEvidence
from sqlalchemy import desc

class SkillGapService:

    @staticmethod
    def _extract_student_evidence(db: Session, user_id: uuid.UUID) -> Dict[str, StudentSkillEvidence]:
        """
        Extracts skill evidence from all available sources for a user and
        normalizes it into a single representation per skill.
        """
        evidence_map = {}
        
        # 1. Resume Evidence
        latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(desc(Resume.uploaded_at)).first()
        if latest_resume and latest_resume.parsed_data:
            # Add explicit skills
            resume_skills = latest_resume.parsed_data.get('skills', [])
            for skill in resume_skills:
                skill_lower = skill.lower().strip()
                if skill_lower not in evidence_map:
                    evidence_map[skill_lower] = StudentSkillEvidence(
                        skill_name=skill,
                        normalized_skill_name=skill_lower,
                        evidence_sources=[],
                        evidence_strength=0.0,
                        numeric_level=None,
                        confidence=0.0,
                        source_details={}
                    )
                
                ev = evidence_map[skill_lower]
                if 'resume_skills' not in ev.evidence_sources:
                    ev.evidence_sources.append('resume_skills')
                    ev.evidence_strength = max(ev.evidence_strength, 0.5)
                    ev.confidence = max(ev.confidence, 0.8)
                    
            # Add project technologies
            resume_projects = latest_resume.parsed_data.get('projects', [])
            for proj in resume_projects:
                techs = proj.get('technologies', [])
                for tech in techs:
                    tech_lower = tech.lower().strip()
                    if tech_lower not in evidence_map:
                        evidence_map[tech_lower] = StudentSkillEvidence(
                            skill_name=tech,
                            normalized_skill_name=tech_lower,
                            evidence_sources=[],
                            evidence_strength=0.0,
                            numeric_level=None,
                            confidence=0.0,
                            source_details={}
                        )
                    ev = evidence_map[tech_lower]
                    if 'resume_projects' not in ev.evidence_sources:
                        ev.evidence_sources.append('resume_projects')
                        # Higher strength/confidence because it was applied in a project
                        ev.evidence_strength = max(ev.evidence_strength, 0.7)
                        ev.confidence = max(ev.confidence, 0.9)
                        
        # 2. Assessment Evidence (Coding, SQL, Technical Quiz, Interview)
        def _add_evidence(skill_canonical: str, strength: float, numeric_lvl: float, source: str, conf: float = 1.0):
            norm = skill_canonical.lower().strip()
            if norm not in evidence_map:
                evidence_map[norm] = StudentSkillEvidence(
                    skill_name=skill_canonical,
                    normalized_skill_name=norm,
                    evidence_sources=[],
                    evidence_strength=0.0,
                    numeric_level=None,
                    confidence=0.0,
                    source_details={}
                )
            ev = evidence_map[norm]
            if source not in ev.evidence_sources:
                ev.evidence_sources.append(source)
            ev.numeric_level = max(ev.numeric_level or 0.0, numeric_lvl)
            ev.evidence_strength = max(ev.evidence_strength, strength)
            ev.confidence = max(ev.confidence, conf)

        # Query profile to get current cycle
        from app.models.profile import Profile
        prof = db.query(Profile).filter(Profile.user_id == user_id).first()
        cycle = prof.assessment_cycle if prof else 1

        assessments = db.query(Assessment).filter(
            Assessment.user_id == user_id,
            (Assessment.assessment_cycle == cycle) | (Assessment.assessment_cycle.is_(None))
        ).all()
        for assmnt in assessments:
            atype = (assmnt.assessment_type or "").lower()
            pct = assmnt.percentage
            if pct is None:
                continue
            
            num_lvl = (pct / 100.0) * 5.0
            strength = pct / 100.0

            # A. Coding Assessment (DSA, algorithmic problem solving, software debugging, libraries, prototyping)
            if atype in ["coding", "coding_run"]:
                if pct >= 40.0:
                    coding_skills = [
                        "DSA", "data structures and algorithms", "computer programming",
                        "debug software", "ICT debugging tools", "develop software prototype",
                        "use software libraries", "programming"
                    ]
                    for cs in coding_skills:
                        _add_evidence(cs, strength, num_lvl, "coding_assessment")

            # B. SQL Assessment (SQL, databases, query languages)
            elif atype == "sql":
                if pct >= 40.0:
                    sql_skills = ["SQL", "use query languages", "relational databases", "DBMS"]
                    for ss in sql_skills:
                        _add_evidence(ss, strength, num_lvl, "sql_assessment")

            # C. Technical Quiz (Domain Technical Concepts)
            elif atype in ["quiz", "quiz_attempt", "applied_quiz"]:
                if pct >= 50.0:
                    quiz_skills = [
                        "OOP", "use object-oriented programming", "object-oriented modelling",
                        "use software design patterns", "engineering principles", "engineering processes",
                        "REST APIs", "web services", "use an application-specific interface"
                    ]
                    for qs in quiz_skills:
                        _add_evidence(qs, strength * 0.9, num_lvl, "quiz_assessment", conf=0.9)

            # D. Interview Assessment
            elif atype in ["interview", "interview_attempt"]:
                if pct >= 40.0:
                    comm_skills = [
                        "Communication", "written communication", "oral communication",
                        "verbal communication", "interpersonal communication", "presentation skills",
                        "reading comprehension", "critical thinking", "active learning"
                    ]
                    for cms in comm_skills:
                        _add_evidence(cms, strength, num_lvl, "interview_assessment")

        # 3. Check InterviewAssessment table if present
        try:
            from app.models.interview_assessment import InterviewAssessment
            interviews = db.query(InterviewAssessment).filter(
                InterviewAssessment.user_id == user_id,
                (InterviewAssessment.assessment_cycle == cycle) | (InterviewAssessment.assessment_cycle.is_(None))
            ).all()
            for inv in interviews:
                cscore = getattr(inv, "communication_score", None)
                if cscore is not None and cscore >= 40.0:
                    c_num = (cscore / 100.0) * 5.0
                    c_str = cscore / 100.0
                    for cms in [
                        "Communication", "written communication", "oral communication",
                        "verbal communication", "interpersonal communication", "presentation skills",
                        "reading comprehension", "critical thinking", "active learning"
                    ]:
                        _add_evidence(cms, c_str, c_num, "interview_assessment")
        except Exception:
            pass

        return evidence_map

    @staticmethod
    def _calculate_gap_and_severity(
        benchmark: RoleSkillBenchmark, 
        student_evidence: Optional[StudentSkillEvidence]
    ) -> Tuple[str, float, str, str]:
        """
        Calculates deterministic gap type, magnitude, severity, and explanation.
        Returns: (gap_type, gap_magnitude, severity, explanation)
        """
        # --- NUMERIC BENCHMARK ---
        if benchmark.required_level is not None:
            req_level = benchmark.required_level
            
            if not student_evidence:
                return (
                    "NO_STUDENT_EVIDENCE", 
                    req_level, 
                    "HIGH" if req_level >= 3.0 else ("MEDIUM" if req_level >= 2.0 else "LOW"),
                    f"Benchmark requires {benchmark.skill_name} at level {req_level:.1f}/5.0, but no student evidence was found."
                )
                
            student_lvl = student_evidence.numeric_level
            
            if student_lvl is None:
                # Student has evidence but no numeric assessment.
                # We assume a base level of competency based on evidence strength (0.0 - 1.0) scaled to 0-5.
                # E.g. resume mention strength 0.5 -> 2.5/5.0
                inferred_level = student_evidence.evidence_strength * 5.0
                student_lvl = inferred_level
            
            gap = max(req_level - student_lvl, 0.0)
            
            if gap == 0.0:
                return (
                    "MATCHED", 
                    0.0, 
                    "MATCHED", 
                    f"Student proficiency ({student_lvl:.1f}) meets or exceeds the required level ({req_level:.1f})."
                )
            
            if gap <= 1.0:
                severity = "LOW"
            elif gap <= 2.0:
                severity = "MEDIUM"
            else:
                severity = "HIGH"
                
            gap_type = "PARTIAL_GAP" if student_lvl > 0 else "COMPETENCY_GAP"
            
            return (
                gap_type, 
                gap, 
                severity, 
                f"Benchmark requires {req_level:.1f}/5.0, but student is currently at {student_lvl:.1f}/5.0 (Gap: {gap:.1f})."
            )
            
        # --- CATEGORICAL BENCHMARK ---
        else:
            relation = (benchmark.source_relation_type or "optional").lower()
            
            # Require valid positive evidence (numeric level >= 2.0 or evidence strength >= 0.4, or non-empty evidence if no numeric score)
            has_valid_evidence = (
                student_evidence is not None and
                (student_evidence.numeric_level is None or student_evidence.numeric_level >= 2.0 or student_evidence.evidence_strength >= 0.4)
            )
            if has_valid_evidence:
                return (
                    "MATCHED", 
                    0.0, 
                    "MATCHED", 
                    f"Student has evidence for this {relation} categorical requirement."
                )
            else:
                if relation == "essential":
                    return (
                        "MISSING_REQUIRED_SKILL", 
                        1.0, 
                        "HIGH", 
                        f"{benchmark.skill_name} is marked as an essential skill for this role, but no student evidence was found."
                    )
                else:
                    return (
                        "OPTIONAL_SKILL_GAP", 
                        0.5, 
                        "LOW", 
                        f"{benchmark.skill_name} is an optional skill for this role without student evidence."
                    )

    @staticmethod
    def _calculate_priority(
        benchmark: RoleSkillBenchmark,
        gap_magnitude: float,
        gap_type: str,
        student_evidence: Optional[StudentSkillEvidence]
    ) -> float:
        """
        Calculates priority = importance_component * gap_component * evidence_component
        """
        if gap_type == "MATCHED":
            return 0.0
            
        # 1. Importance Component
        if benchmark.importance_weight is not None:
            importance_comp = benchmark.importance_weight # 0-1 scale
        else:
            rel = (benchmark.source_relation_type or "").lower()
            importance_comp = 0.8 if rel == "essential" else 0.3
            
        # 2. Gap Component
        if benchmark.required_level is not None:
            gap_comp = min(gap_magnitude / 5.0, 1.0)
        else:
            gap_comp = 1.0 if gap_type == "MISSING_REQUIRED_SKILL" else 0.5
            
        # 3. Evidence Component (How confident are we in the gap? High gap confidence if we have NO evidence)
        evidence_comp = 1.0
        if student_evidence and student_evidence.confidence > 0:
            # We have some evidence, meaning the gap is based on a score, so we are confident in the measurement.
            # If we don't have evidence, we are 100% confident they lack it (based on our system visibility).
            evidence_comp = 0.9 
            
        return importance_comp * gap_comp * evidence_comp

    @staticmethod
    def calculate_skill_gap(db: Session, user_id: uuid.UUID, target_domain: str, target_role: str) -> SkillGapResponse:
        """
        Main deterministic engine entrypoint.
        """
        # 1. Fetch benchmarks
        benchmarks = db.query(RoleSkillBenchmark).filter(
            RoleSkillBenchmark.domain == target_domain,
            RoleSkillBenchmark.role == target_role
        ).all()
        
        if not benchmarks:
            benchmarks = db.query(RoleSkillBenchmark).filter(
                RoleSkillBenchmark.role == target_role
            ).all()

        if not benchmarks:
            from app.core.taxonomy import (
                get_expected_skills_for_role,
                get_expected_skills_for_domain,
                DOMAINS,
                normalize_skill
            )
            expected = get_expected_skills_for_role(target_role, target_domain)
            if not expected and target_domain in DOMAINS:
                expected = get_expected_skills_for_domain(target_domain)
                
            if expected:
                benchmarks = []
                for skill_name, imp in expected:
                    norm = normalize_skill(skill_name)
                    bm = RoleSkillBenchmark(
                        domain=target_domain,
                        role=target_role,
                        skill_name=norm,
                        skill_category=target_domain.split(" ")[0],
                        required_level=float(imp),
                        importance_weight=round(float(imp) / 5.0, 2),
                        source="Curriculum Benchmark",
                        source_version="v1.0",
                        source_relation_type="essential" if imp >= 4 else "optional"
                    )
                    benchmarks.append(bm)
        
        # 2. Extract student evidence
        evidence_map = SkillGapService._extract_student_evidence(db, user_id)
        
        gaps = []
        stats = {
            "total_required": len(benchmarks),
            "matched": 0,
            "missing": 0,
            "competency": 0,
            "optional": 0,
            "high_priority": 0
        }
        
        sources_seen = set()
        from app.core.taxonomy import normalize_skill
        
        for bm in benchmarks:
            sources_seen.add(f"{bm.source} {bm.source_version}")
            
            # Robust matching via direct lowercase and canonical normalization
            bm_skill_lower = bm.skill_name.lower().strip()
            norm_bm = normalize_skill(bm.skill_name).lower()
            
            student_ev = evidence_map.get(bm_skill_lower) or evidence_map.get(norm_bm)
            if not student_ev:
                for ev_k, ev_v in evidence_map.items():
                    if normalize_skill(ev_k).lower() == norm_bm:
                        student_ev = ev_v
                        break
            
            gap_type, gap_magnitude, severity, explanation = SkillGapService._calculate_gap_and_severity(bm, student_ev)
            priority_score = SkillGapService._calculate_priority(bm, gap_magnitude, gap_type, student_ev)
            
            # Tally stats
            if gap_type == "MATCHED":
                stats["matched"] += 1
            elif gap_type in ["MISSING_REQUIRED_SKILL", "NO_STUDENT_EVIDENCE"]:
                stats["missing"] += 1
            elif gap_type in ["COMPETENCY_GAP", "PARTIAL_GAP"]:
                stats["competency"] += 1
            elif gap_type == "OPTIONAL_SKILL_GAP":
                stats["optional"] += 1
                
            if severity == "HIGH":
                stats["high_priority"] += 1
                
            bm_type = "numeric" if bm.required_level is not None else "categorical"
            
            gaps.append(SkillGap(
                skill_name=bm.skill_name,
                skill_category=bm.skill_category,
                role=bm.role,
                benchmark_source=bm.source,
                benchmark_source_version=bm.source_version,
                benchmark_type=bm_type,
                required_level=bm.required_level,
                student_level=student_ev.numeric_level if student_ev else None,
                evidence_present=student_ev is not None,
                evidence_sources=student_ev.evidence_sources if student_ev else [],
                source_relation_type=bm.source_relation_type,
                gap_type=gap_type,
                gap_magnitude=gap_magnitude,
                severity=severity,
                priority_score=priority_score,
                explanation=explanation
            ))
            
        # Sort gaps by priority descending
        gaps.sort(key=lambda x: x.priority_score, reverse=True)
        
        return SkillGapResponse(
            target_role=target_role,
            target_domain=target_domain,
            benchmark_sources=list(sources_seen),
            total_required_skills=stats["total_required"],
            matched_skills=stats["matched"],
            missing_skills=stats["missing"],
            competency_gaps=stats["competency"],
            optional_gaps=stats["optional"],
            high_priority_gaps=stats["high_priority"],
            gaps=gaps
        )
