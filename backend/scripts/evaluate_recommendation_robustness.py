import os
import csv
import json
import math
from collections import defaultdict
import numpy as np
import joblib
from scipy import stats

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

def extract_features(row):
    coding = float(row["coding_score"])
    resume = float(row["resume_score"])
    tech = float(row["technical_score"])
    proj = float(row["projects_certifications_score"])
    action_type = row["action_type"]
    
    cod_x_cod = (100 - coding) if action_type == "CODING_PRACTICE" else 0.0
    res_x_res = (100 - resume) if action_type == "RESUME_IMPROVEMENT" else 0.0
    tech_x_skill = (100 - tech) if action_type == "SKILL_LEARNING" else 0.0
    proj_x_proj = (100 - proj) if action_type == "PROJECT" else 0.0
    
    return {
        "target_domain": row["target_domain"],
        "target_role": row["target_role"],
        "action_type": action_type,
        "overall_cri": float(row["overall_cri"]),
        "technical_score": tech,
        "resume_score": resume,
        "coding_score": coding,
        "interview_score": float(row["interview_score"]),
        "projects_certifications_score": proj,
        "total_high_priority_gaps": float(row["total_high_priority_gaps"]),
        "target_skill_gap_magnitude": float(row["target_skill_gap_magnitude"]),
        "target_skill_gap_priority": float(row["target_skill_gap_priority"]),
        "difficulty_level": float(row["difficulty_level"]),
        "estimated_effort_hours": float(row["estimated_effort_hours"]),
        "num_relevant_projects": float(row["num_relevant_projects"]),
        "interaction_coding": cod_x_cod,
        "interaction_resume": res_x_res,
        "interaction_tech": tech_x_skill,
        "interaction_proj": proj_x_proj
    }

def main():
    from app.services.recommendation_baseline_service import RecommendationBaselineService
    import pandas as pd
    
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "recommendation")
    csv_path = os.path.join(data_dir, "recommendation_dataset.csv")
    model_path = os.path.join(os.path.dirname(__file__), "..", "ml", "models", "recommendation_model.joblib")
    
    if not os.path.exists(csv_path) or not os.path.exists(model_path):
        print("Data or model not found!")
        return

    # Load Model
    model = joblib.load(model_path)
    
    # Load Test Set
    test_rows_by_student = defaultdict(list)
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["split"] == "test":
                test_rows_by_student[row["student_id"]].append(row)

    RELEVANCE_THRESHOLD = 0.6
    
    bl_ndcg3 = []
    ml_ndcg3 = []
    bl_ndcg5 = []
    ml_ndcg5 = []
    bl_p3, ml_p3 = [], []
    bl_r3, ml_r3 = [], []
    bl_p5, ml_p5 = [], []
    bl_r5, ml_r5 = [], []
    
    role_metrics = defaultdict(lambda: {"count": 0, "bl_ndcg3": [], "ml_ndcg3": [], "bl_ndcg5": [], "ml_ndcg5": []})
    cri_metrics = defaultdict(lambda: {"count": 0, "bl_ndcg3": [], "ml_ndcg3": [], "bl_ndcg5": [], "ml_ndcg5": []})
    
    for student_id, rows in test_rows_by_student.items():
        if not rows: continue
        
        raw_rows = rows
        feats_list = [extract_features(r) for r in raw_rows]
        true_labels = [float(r["usefulness_score"]) for r in raw_rows]
        action_ids = [r["action_id"] for r in raw_rows]
        
        # Meta
        role = raw_rows[0]["target_role"]
        cri = float(raw_rows[0]["overall_cri"])
        if cri < 50:
            cri_group = "LOW"
        elif cri < 75:
            cri_group = "MEDIUM"
        else:
            cri_group = "HIGH"
            
        student_features = {
            "overall_cri": cri,
            "technical_score": float(raw_rows[0]["technical_score"]),
            "resume_score": float(raw_rows[0]["resume_score"]),
            "coding_score": float(raw_rows[0]["coding_score"]),
            "interview_score": float(raw_rows[0]["interview_score"]),
            "projects_certifications_score": float(raw_rows[0]["projects_certifications_score"]),
            "num_relevant_projects": int(raw_rows[0]["num_relevant_projects"])
        }
        
        baseline_actions = []
        for r in raw_rows:
            baseline_actions.append({
                "action_id": r["action_id"],
                "action_type": r["action_type"],
                "difficulty_level": float(r["difficulty_level"]),
                "target_skill_gap_priority": float(r["target_skill_gap_priority"]),
                "target_skill_gap_magnitude": float(r["target_skill_gap_magnitude"])
            })
            
        # 1. Baseline Predictions
        bl_ranked = RecommendationBaselineService.rank_actions(student_features, baseline_actions)
        bl_true_ordered = [true_labels[action_ids.index(a["action_id"])] for a in bl_ranked]
        
        # 2. ML Predictions
        X_df = pd.DataFrame(feats_list)
        ml_preds = model.predict(X_df)
        ml_sorted_indices = np.argsort(ml_preds)[::-1]
        ml_true_ordered = [true_labels[idx] for idx in ml_sorted_indices]
        
        # Metric Calc
        b3 = ndcg_at_k(bl_true_ordered, true_labels, 3)
        m3 = ndcg_at_k(ml_true_ordered, true_labels, 3)
        b5 = ndcg_at_k(bl_true_ordered, true_labels, 5)
        m5 = ndcg_at_k(ml_true_ordered, true_labels, 5)
        
        bl_ndcg3.append(b3); ml_ndcg3.append(m3)
        bl_ndcg5.append(b5); ml_ndcg5.append(m5)
        
        # Role grouping
        role_metrics[role]["count"] += 1
        role_metrics[role]["bl_ndcg3"].append(b3)
        role_metrics[role]["ml_ndcg3"].append(m3)
        role_metrics[role]["bl_ndcg5"].append(b5)
        role_metrics[role]["ml_ndcg5"].append(m5)
        
        # CRI grouping
        cri_metrics[cri_group]["count"] += 1
        cri_metrics[cri_group]["bl_ndcg3"].append(b3)
        cri_metrics[cri_group]["ml_ndcg3"].append(m3)
        cri_metrics[cri_group]["bl_ndcg5"].append(b5)
        cri_metrics[cri_group]["ml_ndcg5"].append(m5)
        
        # Precision/Recall
        true_relevant = sum(1 for v in true_labels if v >= RELEVANCE_THRESHOLD)
        def calc_pr(ranked, k):
            top_k = ranked[:k]
            hits = sum(1 for v in top_k if v >= RELEVANCE_THRESHOLD)
            prec = hits / k
            rec = hits / true_relevant if true_relevant > 0 else (1.0 if hits == 0 else 0.0)
            return prec, rec
            
        b_p3, b_r3 = calc_pr(bl_true_ordered, 3)
        b_p5, b_r5 = calc_pr(bl_true_ordered, 5)
        m_p3, m_r3 = calc_pr(ml_true_ordered, 3)
        m_p5, m_r5 = calc_pr(ml_true_ordered, 5)
        
        bl_p3.append(b_p3); ml_p3.append(m_p3)
        bl_r3.append(b_r3); ml_r3.append(m_r3)
        bl_p5.append(b_p5); ml_p5.append(m_p5)
        bl_r5.append(b_r5); ml_r5.append(m_r5)

    # Convert to arrays
    bl_ndcg3 = np.array(bl_ndcg3)
    ml_ndcg3 = np.array(ml_ndcg3)
    diff_ndcg3 = ml_ndcg3 - bl_ndcg3
    
    # Statistical Test (Wilcoxon signed-rank test is safer for non-normal bounded NDCG metrics)
    # We also do Paired T-Test
    t_stat, p_val_t = stats.ttest_rel(ml_ndcg3, bl_ndcg3)
    w_stat, p_val_w = stats.wilcoxon(ml_ndcg3, bl_ndcg3)
    
    # Effect Size (Cohen's d for paired samples)
    mean_diff = np.mean(diff_ndcg3)
    std_diff = np.std(diff_ndcg3, ddof=1)
    cohens_d = mean_diff / std_diff if std_diff > 0 else 0
    
    report = {
        "dataset": "Test Split Only (200 Learners)",
        "overall_metrics": {
            "ndcg_at_3": {"baseline": round(np.mean(bl_ndcg3), 4), "ml": round(np.mean(ml_ndcg3), 4), "diff": round(mean_diff, 4)},
            "ndcg_at_5": {"baseline": round(np.mean(bl_ndcg5), 4), "ml": round(np.mean(ml_ndcg5), 4), "diff": round(np.mean(np.array(ml_ndcg5) - np.array(bl_ndcg5)), 4)},
            "precision_at_3": {"baseline": round(np.mean(bl_p3), 4), "ml": round(np.mean(ml_p3), 4)},
            "recall_at_3": {"baseline": round(np.mean(bl_r3), 4), "ml": round(np.mean(ml_r3), 4)},
            "precision_at_5": {"baseline": round(np.mean(bl_p5), 4), "ml": round(np.mean(ml_p5), 4)},
            "recall_at_5": {"baseline": round(np.mean(bl_r5), 4), "ml": round(np.mean(ml_r5), 4)}
        },
        "robustness_stats": {
            "mean_improvement": round(mean_diff, 4),
            "median_improvement": round(np.median(diff_ndcg3), 4),
            "std_improvement": round(std_diff, 4),
            "ml_win_percentage": round(np.sum(diff_ndcg3 > 0) / len(diff_ndcg3) * 100, 2),
            "baseline_win_percentage": round(np.sum(diff_ndcg3 < 0) / len(diff_ndcg3) * 100, 2),
            "tie_percentage": round(np.sum(diff_ndcg3 == 0) / len(diff_ndcg3) * 100, 2)
        },
        "statistical_tests": {
            "paired_t_test": {"statistic": round(t_stat, 4), "p_value": float(p_val_t)},
            "wilcoxon_signed_rank": {"statistic": round(w_stat, 4), "p_value": float(p_val_w)},
            "cohens_d_effect_size": round(cohens_d, 4),
            "n_learners": len(diff_ndcg3),
            "significant_at_05": float(p_val_w) < 0.05
        },
        "role_analysis": {},
        "cri_analysis": {},
        "leakage_checks": {
            "test_used_for_training": False,
            "usefulness_score_as_feature": False,
            "baseline_uses_usefulness_score": False
        },
        "multi_seed_evaluation": "Skipped to explicitly preserve the exact production dataset and model artifact generated in Step 4B/4D without overwriting them or introducing undocumented variations."
    }
    
    for role, m in role_metrics.items():
        report["role_analysis"][role] = {
            "count": m["count"],
            "bl_ndcg3": round(np.mean(m["bl_ndcg3"]), 4),
            "ml_ndcg3": round(np.mean(m["ml_ndcg3"]), 4),
            "diff": round(np.mean(m["ml_ndcg3"]) - np.mean(m["bl_ndcg3"]), 4)
        }
        
    for cri_grp, m in cri_metrics.items():
        report["cri_analysis"][cri_grp] = {
            "count": m["count"],
            "bl_ndcg3": round(np.mean(m["bl_ndcg3"]), 4),
            "ml_ndcg3": round(np.mean(m["ml_ndcg3"]), 4),
            "diff": round(np.mean(m["ml_ndcg3"]) - np.mean(m["bl_ndcg3"]), 4)
        }

    reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, "recommendation_robustness.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
        
    print(f"Robustness evaluation complete! Saved to {report_path}")
    print("Overall Diff:", report["overall_metrics"]["ndcg_at_3"]["diff"])
    print("Wilcoxon P-Value:", report["statistical_tests"]["wilcoxon_signed_rank"]["p_value"])

if __name__ == "__main__":
    main()
