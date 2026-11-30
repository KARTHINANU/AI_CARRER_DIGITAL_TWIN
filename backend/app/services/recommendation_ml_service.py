import os
import json
import numpy as np
import pandas as pd
import joblib
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.schemas.recommendation import RecommendationItem, RecommendationResponse, RoadmapStep
from app.services.skill_gap_service import SkillGapService
from app.models.cri_result import CRIResult
from app.models.profile import Profile
from app.models.resume import Resume
from app.core.taxonomy import (
    DOMAINS,
    normalize_skill,
    is_skill_relevant_for_role,
    get_domain_for_role,
    get_expected_skills_for_role
)

class RecommendationMLService:
    _model = None
    _metadata = None
    
    @classmethod
    def _load_model(cls):
        if cls._model is not None:
            return
            
        base_dir = os.path.dirname(__file__)
        model_path = os.path.join(base_dir, "..", "..", "ml", "models", "recommendation_model.joblib")
        meta_path = os.path.join(base_dir, "..", "..", "ml", "models", "recommendation_model_metadata.json")
        
        if not os.path.exists(model_path) or not os.path.exists(meta_path):
            raise RuntimeError("Recommendation model artifacts are missing. Ensure Step 4D is complete.")
            
        try:
            cls._model = joblib.load(model_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                cls._metadata = json.load(f)
        except Exception as e:
            raise RuntimeError(f"Failed to load recommendation model: {str(e)}")

    @classmethod
    def generate_candidate_actions(
        cls,
        gap: dict,
        target_role: Optional[str] = None,
        target_domain: Optional[str] = None
    ) -> List[dict]:
        """
        Generates role-aware, actionable candidate learning interventions from an identified skill gap.
        Enforces relevance filtering: unrelated occupational benchmark skills are excluded before ML ranking.
        """
        role = target_role or gap.get("target_role")
        domain = target_domain or gap.get("target_domain")
        raw_skill = gap.get("skill_name", "Unknown Skill")
        
        # 1. Target Role & Domain Filtering Layer
        if role and not is_skill_relevant_for_role(raw_skill, role, domain):
            return []
            
        norm_skill = normalize_skill(raw_skill)
        mag = float(gap.get("gap_magnitude", 0.0))
        pri = float(gap.get("priority_score", 0.0))
        severity = gap.get("severity", "LOW")
        category = gap.get("skill_category", "")

        if gap.get("gap_type") == "MATCHED" or mag <= 0.0:
            return []

        actions = []

        # Canonical category classifications
        coding_skills = {"DSA", "SQL", "Java/Python", "JavaScript", "TypeScript", "Python", "Java", "C++", "C#"}
        architecture_skills = {"System Design", "OOP", "DBMS", "Docker", "Kubernetes", "Cloud", "AWS/Azure/GCP", "Linux", "Network Security"}
        applied_project_skills = {"REST APIs", "React", "Node.js", "HTML/CSS", "Responsive Design", "ETL Pipelines", "Spark", "Airflow", "Power BI", "Data Visualization", "CI/CD"}
        interpersonal_skills = {"Communication", "Presentation Skills", "Stakeholder Management", "Problem Solving", "Product Sense", "Business Analysis"}
        ml_skills = {"Machine Learning", "Deep Learning", "TensorFlow/PyTorch", "NLP", "Transformers", "LLM APIs", "Statistics"}

        # 2. Action Type Mapping based on nature of gap
        # Base Skill Learning Action
        actions.append({
            "action_type": "SKILL_LEARNING",
            "skill_name": norm_skill,
            "target_role": role,
            "title": (
                "Master Core Data Structures and Algorithms Fundamentals" if norm_skill == "DSA" else (
                    "Master Relational Database Architecture & Query Fundamentals" if norm_skill == "SQL" else (
                        "Learn Scalable System Design & Architecture Patterns" if norm_skill == "System Design" else (
                            "Master Object-Oriented Programming & Design Patterns" if norm_skill == "OOP" else (
                                "Master Database Management Systems & Relational Schema Design" if norm_skill == "DBMS" else (
                                    "Practice Structured Technical Communication & STAR Interview Delivery" if norm_skill == "Communication" else
                                    f"Learn {norm_skill} Fundamentals"
                                )
                            )
                        )
                    )
                )
            ),
            "difficulty_level": 2 if severity == "LOW" else (4 if severity in ["HIGH", "CRITICAL"] else 3),
            "estimated_effort_hours": 15 if severity == "LOW" else 30,
            "target_skill_gap_magnitude": mag,
            "target_skill_gap_priority": pri,
            "prerequisites": [],
            "supporting_gap": gap
        })

        # Project Action if it's a high priority, large gap, or applied project skill
        if severity in ["HIGH", "CRITICAL"] or mag > 2.0 or norm_skill in applied_project_skills:
            actions.append({
                "action_type": "PROJECT",
                "skill_name": norm_skill,
                "target_role": role,
                "title": (
                    "Build and Deploy a Production-Ready RESTful API Service" if norm_skill == "REST APIs" else (
                        "Design a High-Throughput Distributed System Architecture" if norm_skill == "System Design" else (
                            "Architect a Modular Object-Oriented Domain Application" if norm_skill == "OOP" else (
                                "Design and Normalize an Enterprise Database Schema with DBMS" if norm_skill == "DBMS" else (
                                    "Build an Interactive Frontend Web Application with React" if norm_skill == "React" else (
                                        "Develop a Scalable Backend API Service with Node.js" if norm_skill == "Node.js" else
                                        f"Build a project utilizing {norm_skill}"
                                    )
                                )
                            )
                        )
                    )
                ),
                "difficulty_level": 4,
                "estimated_effort_hours": 40,
                "target_skill_gap_magnitude": mag,
                "target_skill_gap_priority": pri,
                "prerequisites": [f"{norm_skill} Fundamentals"],
                "supporting_gap": gap
            })

        # Coding practice if it's a coding skill or category indicates programming/tools
        if norm_skill in coding_skills or category in ["Programming", "Software Development", "Tools"]:
            actions.append({
                "action_type": "CODING_PRACTICE",
                "skill_name": norm_skill,
                "target_role": role,
                "title": (
                    f"Solve Algorithmic Problem-Solving Track in {norm_skill}" if norm_skill == "DSA" else (
                        f"Complete Applied Database Querying & Optimization Drills in {norm_skill}" if norm_skill == "SQL" else
                        f"Complete coding exercises for {norm_skill}"
                    )
                ),
                "difficulty_level": 4 if norm_skill == "DSA" else 3,
                "estimated_effort_hours": 25 if norm_skill == "DSA" else 10,
                "target_skill_gap_magnitude": mag,
                "target_skill_gap_priority": pri,
                "prerequisites": ["Foundational Syntax & Concepts"] if norm_skill == "DSA" else [],
                "supporting_gap": gap
            })

        for act in actions:
            act["target_skill"] = norm_skill
            act["action_title"] = act["title"]

        return actions
        
    @classmethod
    def _extract_features(cls, student: dict, action: dict) -> dict:
        coding = student.get("coding_score", 0.0)
        resume = student.get("resume_score", 0.0)
        tech = student.get("technical_score", 0.0)
        proj = student.get("projects_certifications_score", 0.0)
        
        act_type = action["action_type"]
        
        cod_x_cod = (100 - coding) if act_type == "CODING_PRACTICE" else 0.0
        res_x_res = (100 - resume) if act_type == "RESUME_IMPROVEMENT" else 0.0
        tech_x_skill = (100 - tech) if act_type == "SKILL_LEARNING" else 0.0
        proj_x_proj = (100 - proj) if act_type == "PROJECT" else 0.0
        
        return {
            "target_domain": student.get("target_domain", "Unknown"),
            "target_role": student.get("target_role", "Unknown"),
            "action_type": act_type,
            "overall_cri": student.get("overall_cri", 0.0),
            "technical_score": tech,
            "resume_score": resume,
            "coding_score": coding,
            "interview_score": student.get("interview_score", 0.0),
            "projects_certifications_score": proj,
            "total_high_priority_gaps": student.get("total_high_priority_gaps", 0.0),
            "target_skill_gap_magnitude": float(action.get("target_skill_gap_magnitude", 0.0)),
            "target_skill_gap_priority": float(action.get("target_skill_gap_priority", 0.0)),
            "difficulty_level": float(action.get("difficulty_level", 2.0)),
            "estimated_effort_hours": float(action.get("estimated_effort_hours", 10.0)),
            "num_relevant_projects": float(student.get("num_relevant_projects", 0.0)),
            "interaction_coding": cod_x_cod,
            "interaction_resume": res_x_res,
            "interaction_tech": tech_x_skill,
            "interaction_proj": proj_x_proj
        }
        
    @classmethod
    def _generate_explanation(cls, action: dict, student: dict) -> str:
        act_type = action["action_type"]
        skill = action.get("skill_name") or action.get("target_skill") or action.get("supporting_gap") or "General"
        target_role = student.get("target_role", "your target role")
        
        if act_type == "SKILL_LEARNING":
            if skill == "Communication":
                return f"Recommended because interview evaluations show communication clarity and structure gaps essential for a {target_role}."
            return f"Recommended because you have a significant gap in {skill}, an essential skill for your target role."
        elif act_type == "CODING_PRACTICE":
            if student.get("coding_score", 0) < 60:
                return f"Recommended because your coding performance is below target, and practicing {skill} will directly improve it."
            return f"Recommended to build practical applied fluency in {skill}."
        elif act_type == "PROJECT":
            if student.get("projects_certifications_score", 0) < 50 or student.get("num_relevant_projects", 0) == 0:
                return f"Recommended because you lack practical project evidence for your target role. Building a project with {skill} addresses this."
            return f"Recommended to solidify your architecture and integration skills using {skill}."
        elif act_type == "RESUME_IMPROVEMENT":
            return "Recommended to better articulate your existing skills to employers."
        
        return f"Recommended to address your gap in {skill}."

    @classmethod
    def generate_roadmap(
        cls,
        recommendations: List[RecommendationItem],
        target_role: str,
        critical_skills: Optional[List[str]] = None,
        candidate_actions: Optional[List[dict]] = None
    ) -> List[RoadmapStep]:
        """
        Constructs a realistic, comprehensive 12-week learning roadmap that explicitly schedules
        EVERY identified critical skill gap across the pedagogical progression for any domain and role.
        Avoids repetitive duplicate skills across blocks and ensures each critical skill is given
        a dedicated sprint culminating in multi-skill synthesis and role mock evaluation.
        """
        # 1. Determine the ordered list of critical skills to schedule
        crit = []
        if critical_skills:
            for s in critical_skills:
                if s and s not in crit:
                    crit.append(s)

        # Fallback to unique skills in recommendations / candidate_actions if critical_skills is empty
        if not crit and recommendations:
            for r in recommendations:
                s = r.skill_name or r.supporting_gap
                if s and s not in crit:
                    crit.append(s)

        if not crit and candidate_actions:
            for c in candidate_actions:
                s = c.get("skill_name") or c.get("target_skill")
                if s and s not in crit:
                    crit.append(s)

        if not crit:
            return []

        # 2. Build lookup maps for best candidate action titles and types per skill
        action_map = {}
        if candidate_actions:
            for c in candidate_actions:
                sk = c.get("skill_name") or c.get("target_skill")
                if sk and sk not in action_map:
                    action_map[sk] = c

        if recommendations:
            for r in recommendations:
                sk = r.skill_name or r.supporting_gap
                if sk and (sk not in action_map or r.predicted_score > action_map[sk].get("predicted_score", 0)):
                    action_map[sk] = {
                        "title": r.title,
                        "action_type": r.action_type,
                        "reason": r.reason
                    }

        def get_skill_action(skill: str, default_action_type: str = "SKILL_LEARNING"):
            norm = normalize_skill(skill)
            act = action_map.get(skill) or action_map.get(norm)
            if act:
                return act.get("title") or f"Master {skill} Competencies", act.get("action_type") or default_action_type
            
            # Canonical fallback titles based on skill nature
            if skill in ["DSA", "Data Structures", "Algorithms"]:
                return "Master Core Data Structures and Algorithms Fundamentals", "SKILL_LEARNING"
            elif skill in ["DBMS", "SQL", "Databases"]:
                return "Master Database Management Systems & Relational Schema Design", "SKILL_LEARNING"
            elif skill in ["REST APIs", "React", "Node.js", "ETL Pipelines", "Power BI", "Spark"]:
                return f"Build and Deploy a Production-Ready {skill} Service", "PROJECT"
            elif skill in ["System Design", "Cloud", "AWS/Azure/GCP", "Docker", "Kubernetes"]:
                return f"Learn Scalable Architecture & System Design Patterns in {skill}", "PROJECT"
            elif skill in ["Communication", "Presentation Skills"]:
                return "Practice Structured Technical Communication & STAR Interview Delivery", "SKILL_LEARNING"
            elif skill in ["Resume Optimization", "Resume ATS Quality"]:
                return "Optimize Resume ATS Keyword Alignment and Impact Metrics", "RESUME_IMPROVEMENT"
            else:
                return f"Master Applied Fluency & Principles in {skill}", default_action_type

        # Prerequisite pedagogical ordering:
        # Foundation (SKILL_LEARNING) -> Practice (CODING_PRACTICE) -> Applied Project (PROJECT) -> Polish/Synthesis
        prereq_order = {
            "SKILL_LEARNING": 1,
            "CODING_PRACTICE": 2,
            "PROJECT": 3,
            "CERTIFICATION": 4,
            "RESUME_IMPROVEMENT": 5
        }
        crit.sort(key=lambda s: prereq_order.get(get_skill_action(s)[1], 3))

        k = len(crit)
        roadmap: List[RoadmapStep] = []

        if k >= 5:
            # 5 or more critical skills: dedicate Blocks 1-5 to Skills 1-5, Block 6 to full synthesis
            s1, s2, s3, s4, s5 = crit[0], crit[1], crit[2], crit[3], crit[4]
            t1, a1 = get_skill_action(s1, "SKILL_LEARNING")
            t2, a2 = get_skill_action(s2, "SKILL_LEARNING")
            t3, a3 = get_skill_action(s3, "PROJECT")
            t4, a4 = get_skill_action(s4, "PROJECT")
            t5, a5 = get_skill_action(s5, "SKILL_LEARNING")

            roadmap.append(RoadmapStep(
                week_range="Week 1–2", week_start=1, week_end=2,
                title=f"Core Foundations: {t1}",
                description=f"Establish foundational mental models, design principles, and core syntax of {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 3–4", week_start=3, week_end=4,
                title=f"Applied Principles & Architecture: {t2}",
                description=f"Deepen proficiency, schema design, and practical implementation in {s2}.",
                focus_skill=s2, action_type=a2
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 5–6", week_start=5, week_end=6,
                title=f"Service Implementation & Production Workflows: {t3}",
                description=f"Construct and deploy robust, production-ready interfaces and integration pipelines in {s3}.",
                focus_skill=s3, action_type=a3
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 7–8", week_start=7, week_end=8,
                title=f"Distributed Systems & Scalability: {t4}",
                description=f"Tackle complex real-world workflows, caching, fault tolerance, and architectural scalability in {s4}.",
                focus_skill=s4, action_type=a4
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 9–10", week_start=9, week_end=10,
                title=f"Delivery & Behavioral Mastery: {t5}",
                description=f"Hone structured technical articulation, architecture walkthroughs, and behavioral STAR delivery in {s5}.",
                focus_skill=s5, action_type=a5
            ))
            skills_str = ", ".join(crit[:5])
            roadmap.append(RoadmapStep(
                week_range="Week 11–12", week_start=11, week_end=12,
                title=f"Synthesis, Portfolio Polish & {target_role} Mock Evaluation",
                description=f"Integrate all acquired skills ({skills_str}) into an end-to-end portfolio artifact and complete simulated technical interview evaluations tailored for {target_role}.",
                focus_skill="Portfolio & Interview", action_type="SYNTHESIS"
            ))

        elif k == 4:
            s1, s2, s3, s4 = crit[0], crit[1], crit[2], crit[3]
            t1, a1 = get_skill_action(s1, "SKILL_LEARNING")
            t2, a2 = get_skill_action(s2, "SKILL_LEARNING")
            t3, a3 = get_skill_action(s3, "PROJECT")
            t4, a4 = get_skill_action(s4, "PROJECT")

            roadmap.append(RoadmapStep(
                week_range="Week 1–2", week_start=1, week_end=2,
                title=f"Core Foundations: {t1}",
                description=f"Master fundamental mental models, syntax fluency, and core problem-solving methodologies in {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 3–4", week_start=3, week_end=4,
                title=f"Targeted Drills & Architecture: {t2}",
                description=f"Deepen proficiency, schema modeling, and practical query optimization in {s2}.",
                focus_skill=s2, action_type=a2
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 5–6", week_start=5, week_end=6,
                title=f"Applied Fluency & Services: {t3}",
                description=f"Develop hands-on implementation capabilities and solve realistic scenarios in {s3}.",
                focus_skill=s3, action_type=a3
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 7–8", week_start=7, week_end=8,
                title=f"Advanced Workflows & Patterns: {t4}",
                description=f"Tackle complex real-world workflows and optimize execution in {s4}.",
                focus_skill=s4, action_type=a4
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 9–10", week_start=9, week_end=10,
                title=f"Capstone Implementation: Integrating {s1}, {s2}, {s3} & {s4}",
                description=f"Architect and construct an end-to-end deliverable showcasing practical mastery across all critical skills ({s1}, {s2}, {s3}, {s4}).",
                focus_skill=f"{s1} + {s2} + {s3}", action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 11–12", week_start=11, week_end=12,
                title=f"Synthesis, Portfolio Polish & {target_role} Mock Evaluation",
                description=f"Integrate all acquired skills ({s1}, {s2}, {s3}, {s4}) and practice mock technical interview questions tailored for {target_role}.",
                focus_skill="Portfolio & Interview", action_type="SYNTHESIS"
            ))

        elif k == 3:
            s1, s2, s3 = crit[0], crit[1], crit[2]
            t1, a1 = get_skill_action(s1, "SKILL_LEARNING")
            t2, a2 = get_skill_action(s2, "PROJECT")
            t3, a3 = get_skill_action(s3, "PROJECT")

            roadmap.append(RoadmapStep(
                week_range="Week 1–2", week_start=1, week_end=2,
                title=f"Core Foundations: {t1}",
                description=f"Focus on foundational mental models, design principles, and core syntax of {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 3–4", week_start=3, week_end=4,
                title=f"Targeted Drills & Problem Solving: {s1}",
                description=f"Deepen proficiency in {s1} through structured exercises and edge-case handling.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 5–6", week_start=5, week_end=6,
                title=f"Applied Fluency: {t2}",
                description=f"Develop hands-on implementation capabilities and solve realistic scenarios in {s2}.",
                focus_skill=s2, action_type=a2
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 7–8", week_start=7, week_end=8,
                title=f"Advanced Workflows & Patterns: {t3}",
                description=f"Tackle complex real-world workflows and optimize execution in {s3}.",
                focus_skill=s3, action_type=a3
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 9–10", week_start=9, week_end=10,
                title=f"Capstone Implementation: Integrating {s1}, {s2} & {s3}",
                description=f"Architect and construct an end-to-end deliverable showcasing practical mastery of {s1}, {s2}, and {s3}.",
                focus_skill=f"{s2} + {s3}", action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 11–12", week_start=11, week_end=12,
                title=f"Synthesis, Portfolio Polish & {target_role} Mock Evaluation",
                description=f"Integrate all acquired skills ({s1}, {s2}, {s3}) and practice mock technical interview questions tailored for {target_role}.",
                focus_skill="Portfolio & Interview", action_type="SYNTHESIS"
            ))

        elif k == 2:
            s1, s2 = crit[0], crit[1]
            t1, a1 = get_skill_action(s1, "SKILL_LEARNING")
            t2, a2 = get_skill_action(s2, "PROJECT")

            roadmap.append(RoadmapStep(
                week_range="Week 1–2", week_start=1, week_end=2,
                title=f"Core Foundations: {t1}",
                description=f"Master fundamental concepts and mental models in {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 3–4", week_start=3, week_end=4,
                title=f"Targeted Drills & Edge Cases: {s1}",
                description=f"Intensive practical exercises and edge-case handling in {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 5–6", week_start=5, week_end=6,
                title=f"Applied Principles: {t2}",
                description=f"Hands-on implementation and core workflows in {s2}.",
                focus_skill=s2, action_type=a2
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 7–8", week_start=7, week_end=8,
                title=f"Advanced Scenarios & Patterns: {s2}",
                description=f"Tackle complex scenarios and multi-component tasks in {s2}.",
                focus_skill=s2, action_type=a2
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 9–10", week_start=9, week_end=10,
                title=f"Portfolio Integration: Combining {s1} & {s2}",
                description=f"Build an applied portfolio project integrating {s1} and {s2}.",
                focus_skill=f"{s1} + {s2}", action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 11–12", week_start=11, week_end=12,
                title=f"Review & {target_role} Technical Mock Readiness",
                description=f"Conduct simulated technical interview evaluations for {target_role}.",
                focus_skill="Interview Readiness", action_type="SYNTHESIS"
            ))

        elif k == 1:
            s1 = crit[0]
            t1, a1 = get_skill_action(s1, "SKILL_LEARNING")

            roadmap.append(RoadmapStep(
                week_range="Week 1–2", week_start=1, week_end=2,
                title=f"Core Foundations: {t1}",
                description=f"Master fundamental mental models, syntax fluency, and core problem-solving methodologies in {s1}.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 3–4", week_start=3, week_end=4,
                title=f"Targeted Drills & Practical Drills: {s1}",
                description=f"Deepen proficiency in {s1} through structured exercises and edge-case handling.",
                focus_skill=s1, action_type=a1
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 5–6", week_start=5, week_end=6,
                title=f"Applied Fluency: {s1}",
                description=f"Develop hands-on implementation capabilities and solve realistic scenarios in {s1}.",
                focus_skill=s1, action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 7–8", week_start=7, week_end=8,
                title=f"Advanced Workflows & Patterns: {s1}",
                description=f"Tackle complex real-world workflows and optimize execution in {s1}.",
                focus_skill=s1, action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 9–10", week_start=9, week_end=10,
                title=f"Capstone Implementation: {s1}",
                description=f"Architect and construct an end-to-end deliverable showcasing practical mastery of {s1}.",
                focus_skill=s1, action_type="PROJECT"
            ))
            roadmap.append(RoadmapStep(
                week_range="Week 11–12", week_start=11, week_end=12,
                title=f"Synthesis, Portfolio Polish & {target_role} Readiness",
                description=f"Deploy an applied artifact demonstrating {s1} and review interview readiness for {target_role}.",
                focus_skill="Portfolio & Readiness", action_type="SYNTHESIS"
            ))

        return roadmap

    @classmethod
    def get_recommendations(cls, db: Session, user_id: str, top_k: int = 3) -> RecommendationResponse:
        cls._load_model()
        
        # 1. Fetch Profile & fallback to CRIResult target_domain/role if profile values are missing
        profile = db.query(Profile).filter(Profile.user_id == user_id).first()
        cri_result = db.query(CRIResult).filter(CRIResult.user_id == user_id).first()

        target_domain = (profile.target_domain if profile and profile.target_domain else None) or (cri_result.target_domain if cri_result else None)
        target_role = (profile.target_role if profile and profile.target_role else None) or (cri_result.target_role if cri_result else None) or target_domain

        if not target_domain:
            return RecommendationResponse(
                target_role="Unknown",
                cri=0.0,
                recommendation_status="NO_TARGET_ROLE",
                model_version=cls._metadata.get("model_selected", "unknown"),
                recommendations=[],
                roadmap=[]
            )
            
        # 2. Check CRI and missing components
        if not cri_result:
            return RecommendationResponse(
                target_role=target_role,
                target_domain=target_domain,
                cri=0.0,
                recommendation_status="INSUFFICIENT_EVIDENCE",
                missing_components=["all"],
                model_version=cls._metadata.get("model_selected", "unknown"),
                recommendations=[],
                roadmap=[]
            )
            
        missing_comps = []
        if cri_result.missing_components:
            missing_comps = [c.strip() for c in cri_result.missing_components.split(",") if c.strip()]
            
        if len(missing_comps) > 2 or cri_result.cri_score == 0:
            return RecommendationResponse(
                target_role=target_role,
                target_domain=target_domain,
                cri=cri_result.cri_score,
                recommendation_status="INSUFFICIENT_EVIDENCE",
                missing_components=missing_comps,
                model_version=cls._metadata.get("model_selected", "unknown"),
                recommendations=[],
                roadmap=[]
            )
            
        # 3. Fetch Gaps via Deterministic Gap Service
        try:
            gap_response = SkillGapService.calculate_skill_gap(db, user_id, target_domain, target_role)
        except Exception as e:
            raise RuntimeError(f"Skill Gap calculation failed: {str(e)}")
            
        # Resume parsed data & projects
        latest_resume = db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.uploaded_at.desc()).first()
        num_proj = 0
        resume_skills_lower = set()
        res_skills = []
        res_projects = []
        if latest_resume and latest_resume.parsed_data:
            num_proj = len(latest_resume.parsed_data.get("projects", []))
            res_skills = latest_resume.parsed_data.get("skills", [])
            res_projects = latest_resume.parsed_data.get("projects", [])
            for s in res_skills:
                resume_skills_lower.add(normalize_skill(s).lower())
            for p in res_projects:
                for t in p.get("technologies", []):
                    resume_skills_lower.add(normalize_skill(t).lower())

        # Determine ground-truth skill gaps from CRI calculation
        from app.api.routes.cri import calculate_skill_gaps
        domain_data = DOMAINS.get(target_domain, {})
        c_assessment_type = domain_data.get("assessment", "coding")
        
        cri_gaps = []
        try:
            cri_gaps = calculate_skill_gaps(
                domain_data, res_skills, res_projects,
                assessment_scores={
                    "T": cri_result.technical_score,
                    "C": cri_result.assessment_score,
                    "I": cri_result.communication_score,
                    "c_type": c_assessment_type
                }
            )
        except Exception:
            cri_gaps = []

        unmet_cri_skills = [g["skill"] for g in cri_gaps if not g.get("has", False)]
        unmet_cri_norm_lower = {normalize_skill(s).lower() for s in unmet_cri_skills}
            
        student_data = {
            "target_domain": target_domain,
            "target_role": target_role,
            "overall_cri": cri_result.cri_score,
            "technical_score": cri_result.technical_score,
            "resume_score": cri_result.resume_score,
            "coding_score": cri_result.assessment_score,
            "interview_score": cri_result.communication_score,
            "projects_certifications_score": cri_result.project_certification_score,
            "total_high_priority_gaps": gap_response.high_priority_gaps if gap_response else 0,
            "num_relevant_projects": num_proj
        }
        
        # 4. Generate Candidate Actions (Relevance & Semantic Bridge Layer)
        candidates = []
        covered_norm_skills = set()

        # A. Process benchmark gaps, filtering out unrelated occupational skills and already-matched skills
        if gap_response and gap_response.gaps:
            for gap in gap_response.gaps:
                gap_dict = gap.model_dump() if hasattr(gap, "model_dump") else (gap if isinstance(gap, dict) else gap.__dict__)
                severity = gap_dict.get("severity") or getattr(gap, "severity", "")
                skill_name = gap_dict.get("skill_name") or getattr(gap, "skill_name", "")
                gap_type = gap_dict.get("gap_type") or getattr(gap, "gap_type", "")
                gap_mag = float(gap_dict.get("gap_magnitude") or getattr(gap, "gap_magnitude", 0.0))

                # Skip skills already matched by student evidence
                if gap_type == "MATCHED" or gap_mag == 0.0:
                    continue

                if severity in ["HIGH", "CRITICAL", "MEDIUM"] and skill_name:
                    # Relevance check: strictly discard irrelevant occupational items
                    if is_skill_relevant_for_role(skill_name, target_role, target_domain):
                        norm = normalize_skill(skill_name)
                        norm_lower = norm.lower()
                        covered_norm_skills.add(norm_lower)
                        candidates.extend(cls.generate_candidate_actions(gap_dict, target_role, target_domain))

        # B. Check expected domain curriculum skills from taxonomy.py
        expected_skills = get_expected_skills_for_role(target_role, target_domain)
        for exp_skill, importance in expected_skills:
            norm_exp = normalize_skill(exp_skill)
            norm_exp_lower = norm_exp.lower()

            # If this skill is an active unmet gap in the student's CRI Digital Twin, it is NOT demonstrated
            if norm_exp_lower in unmet_cri_norm_lower or exp_skill in unmet_cri_skills:
                is_demonstrated = False
            else:
                is_demonstrated = False
                if norm_exp_lower in resume_skills_lower:
                    is_demonstrated = True

                # Check slash skills like Java/Python
                if not is_demonstrated and "/" in exp_skill:
                    for sub in exp_skill.split("/"):
                        if normalize_skill(sub).lower() in resume_skills_lower:
                            is_demonstrated = True
                            break

                # Coding Test verification across all roles (DSA & programming skills)
                if not is_demonstrated and student_data.get("coding_score", 0) >= 60.0:
                    if norm_exp_lower in ["dsa", "java/python", "javascript", "python", "java", "c++", "c#", "node.js"]:
                        is_demonstrated = True

                # SQL Test verification across data roles
                if not is_demonstrated:
                    domain_assessment = DOMAINS.get(target_domain, {}).get("assessment", "coding")
                    if domain_assessment == "sql" and student_data.get("coding_score", 0) >= 60.0:
                        if norm_exp_lower in ["sql", "dbms"]:
                            is_demonstrated = True

                # Interview Assessment verification across all roles (Communication)
                if not is_demonstrated and student_data.get("interview_score", 0) >= 60.0:
                    if norm_exp_lower in ["communication", "presentation skills"]:
                        is_demonstrated = True

                # Technical Quiz verification
                if not is_demonstrated and student_data.get("technical_score", 0) >= 70.0:
                    if norm_exp_lower in ["oop", "dbms", "sql", "git", "rest apis", "statistics", "networking basics"]:
                        is_demonstrated = True

                # Check if SkillGapService marked it as MATCHED
                if not is_demonstrated and gap_response and gap_response.gaps:
                    for g in gap_response.gaps:
                        g_dict = g.model_dump() if hasattr(g, "model_dump") else (g if isinstance(g, dict) else g.__dict__)
                        g_norm = normalize_skill(g_dict.get("skill_name", "")).lower()
                        if g_norm == norm_exp_lower and (g_dict.get("gap_type") == "MATCHED" or float(g_dict.get("gap_magnitude", 0)) == 0.0):
                            is_demonstrated = True
                            break

            if not is_demonstrated:
                domain_gap = {
                    "skill_name": norm_exp,
                    "gap_magnitude": float(importance),
                    "priority_score": min(1.0, importance / 5.0),
                    "severity": "CRITICAL" if importance >= 5 else ("HIGH" if importance >= 4 else "MEDIUM"),
                    "skill_category": "Core Role Skill",
                    "benchmark_source": "Role Curriculum Benchmark",
                    "target_role": target_role,
                    "target_domain": target_domain
                }
                candidates.extend(cls.generate_candidate_actions(domain_gap, target_role, target_domain))

        # C. Inject Resume Improvement if resume structural quality is below target
        if cri_result.resume_score < 75:
            candidates.append({
                "action_type": "RESUME_IMPROVEMENT",
                "skill_name": "Resume Optimization",
                "target_role": target_role,
                "title": "Optimize Resume ATS Keyword Alignment and Impact Metrics",
                "difficulty_level": 2,
                "estimated_effort_hours": 5,
                "target_skill_gap_magnitude": 0.0,
                "target_skill_gap_priority": 1.0 if cri_result.resume_score < 40 else 0.5,
                "prerequisites": [],
                "supporting_gap": {"benchmark_source": "Platform Standard", "skill_name": "Resume ATS Quality"}
            })

        # 5. Candidate Deduplication Layer
        deduped = {}
        for c in candidates:
            key = (c.get("skill_name"), c.get("action_type"))
            if key not in deduped:
                deduped[key] = c
            else:
                if c.get("target_skill_gap_priority", 0) > deduped[key].get("target_skill_gap_priority", 0):
                    deduped[key] = c
        candidates = list(deduped.values())

        if not candidates:
            return RecommendationResponse(
                target_role=target_role,
                target_domain=target_domain,
                cri=cri_result.cri_score,
                recommendation_status="NO_CANDIDATE_ACTIONS",
                model_version=cls._metadata.get("model_selected", "unknown"),
                recommendations=[],
                roadmap=[]
            )

        # 6. Extract Feature Vectors (100% compatible with trained RF model schema)
        X_dicts = [cls._extract_features(student_data, c) for c in candidates]
        X_df = pd.DataFrame(X_dicts)
        
        # 7. Predict Usefulness with Trained Random Forest
        preds = cls._model.predict(X_df)
        
        # 8. Sort by Predicted Usefulness & Enforce Skill Diversification
        scored_candidates = []
        for i, cand in enumerate(candidates):
            cand["predicted_score"] = float(preds[i])
            scored_candidates.append(cand)
            
        scored_candidates.sort(key=lambda x: x["predicted_score"], reverse=True)

        # Diversify top recommendations across distinct critical skills
        top_candidates = []
        seen_skills = set()

        # Pass 1: Select highest-scoring action for each distinct skill
        for cand in scored_candidates:
            skill = cand.get("skill_name") or cand.get("target_skill") or "General"
            if skill not in seen_skills:
                top_candidates.append(cand)
                seen_skills.add(skill)
                if len(top_candidates) >= top_k:
                    break

        # Pass 2: If slots remain, fill with next best scored candidates
        if len(top_candidates) < top_k:
            for cand in scored_candidates:
                if cand not in top_candidates:
                    top_candidates.append(cand)
                    if len(top_candidates) >= top_k:
                        break
        
        # 9. Format Recommendation Items
        results = []
        for i, cand in enumerate(top_candidates):
            gap_dict = cand.get("supporting_gap", {})
            reason = cls._generate_explanation(cand, student_data)
            
            results.append(RecommendationItem(
                rank=i+1,
                action_type=cand["action_type"],
                skill_name=cand.get("skill_name"),
                title=cand["title"],
                predicted_score=round(cand["predicted_score"], 4),
                priority="HIGH" if cand["predicted_score"] > 0.6 else "MEDIUM",
                reason=reason,
                supporting_gap=gap_dict.get("skill_name", gap_dict.get("benchmark_source", "General")),
                benchmark_source=gap_dict.get("benchmark_source", "Platform Standard"),
                difficulty_level=int(cand["difficulty_level"]),
                estimated_effort_hours=int(cand["estimated_effort_hours"]),
                prerequisites=cand.get("prerequisites", [])
            ))

        # 10. Generate Suggested 12-Week Prerequisite-Ordered Learning Roadmap covering ALL critical skills
        roadmap = cls.generate_roadmap(
            recommendations=results,
            target_role=target_role,
            critical_skills=unmet_cri_skills,
            candidate_actions=scored_candidates
        )
            
        return RecommendationResponse(
            target_role=target_role,
            target_domain=target_domain,
            cri=cri_result.cri_score,
            recommendation_status="READY",
            missing_components=missing_comps,
            model_version=cls._metadata.get("model_selected", "unknown"),
            recommendations=results,
            roadmap=roadmap
        )
