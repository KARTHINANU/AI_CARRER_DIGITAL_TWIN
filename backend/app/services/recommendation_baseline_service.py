from typing import List, Dict, Any

class RecommendationBaselineService:
    """
    A transparent, deterministic rule-based engine to rank candidate learning actions.
    This serves as the baseline for evaluating future ML models.
    """
    
    @staticmethod
    def calculate_baseline_score(student_features: Dict[str, Any], action_features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates a deterministic baseline score for a candidate action without using the target label.
        
        Args:
            student_features: Dict containing CRI scores, gap aggregates, and momentum.
            action_features: Dict containing action metadata (type, difficulty) and specific gap details.
            
        Returns:
            Dict with baseline_score, ranking, and explanation reasons.
        """
        score = 0.0
        reasons = []
        
        # 1. Base Priority driven by the Skill Gap Engine's priority calculation (Max 0.4)
        gap_priority = float(action_features.get("target_skill_gap_priority", 0.0))
        priority_contrib = gap_priority * 0.4
        score += priority_contrib
        if priority_contrib > 0.2:
            reasons.append(f"High base gap priority ({gap_priority:.2f})")
            
        # 2. Gap Magnitude (Max 0.2)
        gap_magnitude = float(action_features.get("target_skill_gap_magnitude", 0.0))
        magnitude_contrib = (gap_magnitude / 5.0) * 0.2
        score += magnitude_contrib
        if magnitude_contrib > 0.1:
            reasons.append(f"Significant skill gap magnitude ({gap_magnitude:.2f}/5.0)")
            
        # 3. CRI Component Alignment (Max 0.3)
        # Match specific action types to underlying CRI weaknesses
        action_type = action_features.get("action_type", "")
        alignment_score = 0.0
        
        if action_type == "CODING_PRACTICE":
            coding_score = float(student_features.get("coding_score", 100))
            alignment_score = ((100 - coding_score) / 100) * 0.3
            if alignment_score > 0.15:
                reasons.append("Aligns perfectly with your coding weakness")
                
        elif action_type == "RESUME_IMPROVEMENT":
            resume_score = float(student_features.get("resume_score", 100))
            alignment_score = ((100 - resume_score) / 100) * 0.3
            if alignment_score > 0.15:
                reasons.append("Highly aligned with your resume deficit")
                
        elif action_type == "PROJECT":
            p_score = float(student_features.get("projects_certifications_score", 100))
            num_proj = int(student_features.get("num_relevant_projects", 0))
            alignment_score = ((100 - p_score) / 100) * 0.2
            if num_proj == 0:
                alignment_score += 0.1
                reasons.append("You lack relevant project evidence")
            elif alignment_score > 0.1:
                reasons.append("Aligns with project experience gap")
                
        elif action_type == "INTERVIEW_PRACTICE":
            interview_score = float(student_features.get("interview_score", 100))
            alignment_score = ((100 - interview_score) / 100) * 0.3
            if alignment_score > 0.15:
                reasons.append("Addresses your interview weakness")
                
        elif action_type == "SKILL_LEARNING":
            # General skill learning is universally helpful, but scales with technical gap
            tech_score = float(student_features.get("technical_score", 100))
            alignment_score = ((100 - tech_score) / 100) * 0.2
            if alignment_score > 0.1:
                reasons.append("Strengthens your core technical foundation")

        score += alignment_score
        
        # 4. Difficulty / Prerequisite Handling (Penalty up to -0.3)
        # Note: Since explicit boolean prerequisites aren't in the CSV schema, we proxy it 
        # by heavily penalizing high difficulty actions for students with low overall CRI.
        difficulty = float(action_features.get("difficulty_level", 1))
        cri = float(student_features.get("overall_cri", 100))
        
        difficulty_ratio = difficulty / 5.0
        cri_ratio = cri / 100.0
        
        if difficulty_ratio > cri_ratio + 0.3:
            # Action is significantly harder than the student's current overall readiness
            score -= 0.3
            reasons.append(f"Warning: Difficulty level {difficulty} may be too advanced for your current baseline")
        elif difficulty_ratio > cri_ratio + 0.1:
            score -= 0.1
            reasons.append(f"Warning: Challenging difficulty relative to your baseline")
            
        # Ensure score is normalized to [0, 1]
        final_score = max(0.0, min(1.0, score))
        
        if not reasons:
            reasons.append("General readiness improvement")
            
        return {
            "action_id": action_features.get("action_id", "unknown"),
            "action_type": action_type,
            "baseline_score": round(final_score, 4),
            "reasons": reasons
        }
        
    @classmethod
    def rank_actions(cls, student_features: Dict[str, Any], actions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculates baseline scores for all candidate actions and ranks them descending.
        """
        scored_actions = []
        for action in actions:
            result = cls.calculate_baseline_score(student_features, action)
            scored_actions.append(result)
            
        # Sort descending by baseline_score
        scored_actions.sort(key=lambda x: x["baseline_score"], reverse=True)
        
        # Assign ranking index
        for idx, item in enumerate(scored_actions):
            item["ranking"] = idx + 1
            
        return scored_actions
