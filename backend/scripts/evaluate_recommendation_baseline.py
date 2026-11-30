import os
import csv
import json
import math
from collections import defaultdict
import numpy as np

def dcg_at_k(relevances, k):
    relevances = np.asarray(relevances, dtype=float)[:k]
    if relevances.size:
        return np.sum(relevances / np.log2(np.arange(2, relevances.size + 2)))
    return 0.0

def ndcg_at_k(pred_relevances, true_relevances, k):
    dcg = dcg_at_k(pred_relevances, k)
    idcg = dcg_at_k(sorted(true_relevances, reverse=True), k)
    if idcg == 0:
        return 0.0
    return dcg / idcg

def evaluate_baseline():
    from app.services.recommendation_baseline_service import RecommendationBaselineService
    
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "recommendation")
    csv_path = os.path.join(data_dir, "recommendation_dataset.csv")
    
    if not os.path.exists(csv_path):
        print("Dataset not found!")
        return

    # Group data by student_id, keeping only the TEST split
    test_students = defaultdict(list)
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["split"] == "test":
                test_students[row["student_id"]].append(row)
                
    if not test_students:
        print("No test students found!")
        return

    # Define Relevance Threshold for Precision/Recall
    RELEVANCE_THRESHOLD = 0.6
    
    metrics = {
        "precision_at_3": [],
        "recall_at_3": [],
        "ndcg_at_3": [],
        "precision_at_5": [],
        "recall_at_5": [],
        "ndcg_at_5": []
    }
    
    for student_id, rows in test_students.items():
        if not rows:
            continue
            
        # Parse features
        student_features = {
            "overall_cri": float(rows[0]["overall_cri"]),
            "technical_score": float(rows[0]["technical_score"]),
            "resume_score": float(rows[0]["resume_score"]),
            "coding_score": float(rows[0]["coding_score"]),
            "interview_score": float(rows[0]["interview_score"]),
            "projects_certifications_score": float(rows[0]["projects_certifications_score"]),
            "num_relevant_projects": int(rows[0]["num_relevant_projects"])
        }
        
        actions = []
        true_labels = {}
        
        for r in rows:
            act_id = r["action_id"]
            action_feat = {
                "action_id": act_id,
                "action_type": r["action_type"],
                "difficulty_level": float(r["difficulty_level"]),
                "target_skill_gap_priority": float(r["target_skill_gap_priority"]),
                "target_skill_gap_magnitude": float(r["target_skill_gap_magnitude"])
            }
            actions.append(action_feat)
            true_labels[act_id] = float(r["usefulness_score"])
            
        # 1. Rank using baseline (NO access to true_labels)
        ranked = RecommendationBaselineService.rank_actions(student_features, actions)
        
        # 2. Extract relevances in predicted order
        pred_relevances = [true_labels[item["action_id"]] for item in ranked]
        true_all_relevances = list(true_labels.values())
        
        # 3. Calculate NDCG
        metrics["ndcg_at_3"].append(ndcg_at_k(pred_relevances, true_all_relevances, 3))
        metrics["ndcg_at_5"].append(ndcg_at_k(pred_relevances, true_all_relevances, 5))
        
        # 4. Calculate Precision/Recall
        true_relevant_total = sum(1 for v in true_all_relevances if v >= RELEVANCE_THRESHOLD)
        
        def calc_pr(k):
            top_k_pred = pred_relevances[:k]
            hits = sum(1 for v in top_k_pred if v >= RELEVANCE_THRESHOLD)
            prec = hits / k
            rec = hits / true_relevant_total if true_relevant_total > 0 else (1.0 if hits == 0 else 0.0) # Graceful fallback
            return prec, rec
            
        p3, r3 = calc_pr(3)
        p5, r5 = calc_pr(5)
        
        metrics["precision_at_3"].append(p3)
        metrics["recall_at_3"].append(r3)
        metrics["precision_at_5"].append(p5)
        metrics["recall_at_5"].append(r5)
        
    # Aggregate
    final_report = {
        "dataset_split": "test",
        "num_test_learners": len(test_students),
        "metrics": {
            "ndcg_at_3": round(np.mean(metrics["ndcg_at_3"]), 4),
            "precision_at_3": round(np.mean(metrics["precision_at_3"]), 4),
            "recall_at_3": round(np.mean(metrics["recall_at_3"]), 4),
            "ndcg_at_5": round(np.mean(metrics["ndcg_at_5"]), 4),
            "precision_at_5": round(np.mean(metrics["precision_at_5"]), 4),
            "recall_at_5": round(np.mean(metrics["recall_at_5"]), 4)
        },
        "methodology": {
            "baseline_algorithm": "Deterministic Rule-Based Weighted Sum (RecommendationBaselineService)",
            "features_used": ["gap_priority", "gap_magnitude", "CRI components", "difficulty_level"],
            "target_leakage_checks": "usefulness_score explicitly excluded from baseline calculation",
            "evaluation_grouping": "Metrics calculated per-learner and averaged across test set"
        }
    }
    
    # Save Report
    reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, "recommendation_baseline_evaluation.json")
    
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(final_report, f, indent=4)
        
    print("Baseline evaluation complete!")
    print(json.dumps(final_report, indent=2))

if __name__ == "__main__":
    evaluate_baseline()
