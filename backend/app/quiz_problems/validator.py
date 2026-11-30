import random
from typing import List, Dict, Any
from .problems import QUIZ_PROBLEMS

def get_questions_for_domain(domain: str, count: int = 10) -> List[Dict[str, Any]]:
    domain_problems = [p for p in QUIZ_PROBLEMS if p["domain"] == domain]
    
    # Fallback to similar domains if not enough questions
    if len(domain_problems) < count:
        if "Development" in domain:
            fallback_domains = ["Software Development", "Backend Development", "Full-Stack Development"]
        elif "Data" in domain or "AI" in domain or "Machine Learning" in domain:
            fallback_domains = ["Data Science", "Data Analytics", "AI / Machine Learning", "Generative AI / NLP"]
        elif "Cloud" in domain or "DevOps" in domain:
            fallback_domains = ["Cloud Computing", "DevOps / SRE"]
        elif "Security" in domain or "Networking" in domain:
            fallback_domains = ["Cybersecurity", "Networking / Infrastructure"]
        else:
            fallback_domains = ["Consulting / Product / Business Technology", "Testing / QA"]
            
        domain_problems = [p for p in QUIZ_PROBLEMS if p["domain"] in fallback_domains]
        
    # If still not enough, just use all problems
    if len(domain_problems) < count:
        domain_problems = QUIZ_PROBLEMS
        
    selected = random.sample(domain_problems, min(count, len(domain_problems)))
    
    # Format for frontend and randomize options
    frontend_questions = []
    for q in selected:
        opts = list(q["options"])
        random.shuffle(opts)
        frontend_questions.append({
            "id": q["id"],
            "question": q["question"],
            "options": opts,
            "difficulty": q["difficulty"]
        })
        
    return frontend_questions

def evaluate_quiz(question_ids: List[str], submitted_answers: Dict[str, str]) -> Dict[str, Any]:
    score = 0
    total = len(question_ids)
    results = {}
    
    for q_id in question_ids:
        # Find the question
        problem = next((p for p in QUIZ_PROBLEMS if p["id"] == q_id), None)
        if problem:
            correct = problem["correct_answer"]
            submitted = submitted_answers.get(q_id)
            is_correct = submitted == correct
            if is_correct:
                score += 1
            results[q_id] = {
                "correct": is_correct,
                "correct_answer": correct,
                "submitted_answer": submitted
            }
                
    percentage = (score / total * 100) if total > 0 else 0
    return {
        "score": score,
        "max_score": total,
        "percentage": percentage,
        "results": results
    }
