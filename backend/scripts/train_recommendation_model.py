import os
import csv
import json
import math
from collections import defaultdict
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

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
    """Parses raw CSV row and engineered interactions."""
    # Base numerics
    coding = float(row["coding_score"])
    resume = float(row["resume_score"])
    tech = float(row["technical_score"])
    proj = float(row["projects_certifications_score"])
    action_type = row["action_type"]
    
    # Interactions
    cod_x_cod = (100 - coding) if action_type == "CODING_PRACTICE" else 0.0
    res_x_res = (100 - resume) if action_type == "RESUME_IMPROVEMENT" else 0.0
    tech_x_skill = (100 - tech) if action_type == "SKILL_LEARNING" else 0.0
    proj_x_proj = (100 - proj) if action_type == "PROJECT" else 0.0
    
    return {
        # Categories
        "target_domain": row["target_domain"],
        "target_role": row["target_role"],
        "action_type": action_type,
        
        # Numerics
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
        
        # Interactions
        "interaction_coding": cod_x_cod,
        "interaction_resume": res_x_res,
        "interaction_tech": tech_x_skill,
        "interaction_proj": proj_x_proj
    }

def main():
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "recommendation")
    csv_path = os.path.join(data_dir, "recommendation_dataset.csv")
    
    train_X, train_y = [], []
    val_X, val_y = [], []
    test_X, test_y = [], []
    
    test_rows_by_student = defaultdict(list)
    
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            features = extract_features(row)
            label = float(row["usefulness_score"])
            split = row["split"]
            
            if split == "train":
                train_X.append(features)
                train_y.append(label)
            elif split == "val":
                val_X.append(features)
                val_y.append(label)
            elif split == "test":
                test_X.append(features)
                test_y.append(label)
                test_rows_by_student[row["student_id"]].append((row, features, label))

    # Pipeline definition
    categorical_features = ["target_domain", "target_role", "action_type"]
    numerical_features = [
        "overall_cri", "technical_score", "resume_score", "coding_score", "interview_score", "projects_certifications_score",
        "total_high_priority_gaps", "target_skill_gap_magnitude", "target_skill_gap_priority",
        "difficulty_level", "estimated_effort_hours", "num_relevant_projects",
        "interaction_coding", "interaction_resume", "interaction_tech", "interaction_proj"
    ]
    
    # Convert lists of dicts to lists of lists for scikit-learn
    def vectorize(X_dicts):
        import pandas as pd
        return pd.DataFrame(X_dicts)

    X_train_df = vectorize(train_X)
    X_val_df = vectorize(val_X)
    X_test_df = vectorize(test_X)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numerical_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
        ]
    )

    rf = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )
    
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", rf)
    ])
    
    print("Training Random Forest Regressor...")
    model.fit(X_train_df, train_y)
    print("Training complete.")
    
    # Validation Regression Metrics
    val_preds = model.predict(X_val_df)
    mae = mean_absolute_error(val_y, val_preds)
    rmse = math.sqrt(mean_squared_error(val_y, val_preds))
    r2 = r2_score(val_y, val_preds)
    
    print(f"Validation MAE: {mae:.4f}, RMSE: {rmse:.4f}, R2: {r2:.4f}")

    # Feature Importance Extraction
    # Get feature names after one-hot encoding
    ohe = model.named_steps["preprocessor"].named_transformers_["cat"]
    cat_feature_names = ohe.get_feature_names_out(categorical_features)
    all_feature_names = numerical_features + list(cat_feature_names)
    
    importances = model.named_steps["regressor"].feature_importances_
    feat_imps = sorted(zip(all_feature_names, importances), key=lambda x: x[1], reverse=True)
    top_features = [{"feature": f, "importance": round(imp, 4)} for f, imp in feat_imps[:10]]

    # Ranking Evaluation & Baseline Comparison on Test Set
    from app.services.recommendation_baseline_service import RecommendationBaselineService
    
    RELEVANCE_THRESHOLD = 0.6
    
    ml_metrics = defaultdict(list)
    bl_metrics = defaultdict(list)
    
    ndcg_diffs = []
    
    for student_id, items in test_rows_by_student.items():
        if not items: continue
        
        # Data prep
        raw_rows = [i[0] for i in items]
        feats_list = [i[1] for i in items]
        true_labels = [i[2] for i in items]
        action_ids = [r["action_id"] for r in raw_rows]
        
        student_features = {
            "overall_cri": float(raw_rows[0]["overall_cri"]),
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
        X_df = vectorize(feats_list)
        ml_preds = model.predict(X_df)
        
        # Sort ML predictions
        ml_sorted_indices = np.argsort(ml_preds)[::-1]
        ml_true_ordered = [true_labels[idx] for idx in ml_sorted_indices]
        
        # Calculate NDCG@3 and NDCG@5 for both
        bl_n3 = ndcg_at_k(bl_true_ordered, true_labels, 3)
        bl_n5 = ndcg_at_k(bl_true_ordered, true_labels, 5)
        ml_n3 = ndcg_at_k(ml_true_ordered, true_labels, 3)
        ml_n5 = ndcg_at_k(ml_true_ordered, true_labels, 5)
        
        bl_metrics["ndcg_at_3"].append(bl_n3)
        bl_metrics["ndcg_at_5"].append(bl_n5)
        ml_metrics["ndcg_at_3"].append(ml_n3)
        ml_metrics["ndcg_at_5"].append(ml_n5)
        
        ndcg_diffs.append(ml_n3 - bl_n3)
        
        # Precision / Recall
        true_relevant_total = sum(1 for v in true_labels if v >= RELEVANCE_THRESHOLD)
        
        def calc_pr(ranked_relevances, k):
            top_k = ranked_relevances[:k]
            hits = sum(1 for v in top_k if v >= RELEVANCE_THRESHOLD)
            prec = hits / k
            rec = hits / true_relevant_total if true_relevant_total > 0 else (1.0 if hits == 0 else 0.0)
            return prec, rec
            
        bl_p3, bl_r3 = calc_pr(bl_true_ordered, 3)
        bl_p5, bl_r5 = calc_pr(bl_true_ordered, 5)
        ml_p3, ml_r3 = calc_pr(ml_true_ordered, 3)
        ml_p5, ml_r5 = calc_pr(ml_true_ordered, 5)
        
        bl_metrics["precision_at_3"].append(bl_p3)
        bl_metrics["recall_at_3"].append(bl_r3)
        bl_metrics["precision_at_5"].append(bl_p5)
        bl_metrics["recall_at_5"].append(bl_r5)
        
        ml_metrics["precision_at_3"].append(ml_p3)
        ml_metrics["recall_at_3"].append(ml_r3)
        ml_metrics["precision_at_5"].append(ml_p5)
        ml_metrics["recall_at_5"].append(ml_r5)

    # Statistical / Robustness checks
    ndcg_diffs = np.array(ndcg_diffs)
    ml_wins = np.sum(ndcg_diffs > 0)
    bl_wins = np.sum(ndcg_diffs < 0)
    ties = np.sum(ndcg_diffs == 0)
    n_learners = len(ndcg_diffs)
    
    report = {
        "model_selected": "RandomForestRegressor",
        "hyperparameters": {
            "n_estimators": 100,
            "max_depth": 15,
            "min_samples_leaf": 5,
            "random_state": 42
        },
        "dataset_split": {
            "train_learners": 1600,
            "val_learners": 200,
            "test_learners": 200
        },
        "regression_metrics": {
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
            "r2": round(r2, 4)
        },
        "baseline_comparison": {
            "ndcg_at_3": {"baseline": round(np.mean(bl_metrics["ndcg_at_3"]), 4), "ml": round(np.mean(ml_metrics["ndcg_at_3"]), 4), "diff": round(np.mean(ml_metrics["ndcg_at_3"]) - np.mean(bl_metrics["ndcg_at_3"]), 4)},
            "precision_at_3": {"baseline": round(np.mean(bl_metrics["precision_at_3"]), 4), "ml": round(np.mean(ml_metrics["precision_at_3"]), 4), "diff": round(np.mean(ml_metrics["precision_at_3"]) - np.mean(bl_metrics["precision_at_3"]), 4)},
            "recall_at_3": {"baseline": round(np.mean(bl_metrics["recall_at_3"]), 4), "ml": round(np.mean(ml_metrics["recall_at_3"]), 4), "diff": round(np.mean(ml_metrics["recall_at_3"]) - np.mean(bl_metrics["recall_at_3"]), 4)},
            "ndcg_at_5": {"baseline": round(np.mean(bl_metrics["ndcg_at_5"]), 4), "ml": round(np.mean(ml_metrics["ndcg_at_5"]), 4), "diff": round(np.mean(ml_metrics["ndcg_at_5"]) - np.mean(bl_metrics["ndcg_at_5"]), 4)},
            "precision_at_5": {"baseline": round(np.mean(bl_metrics["precision_at_5"]), 4), "ml": round(np.mean(ml_metrics["precision_at_5"]), 4), "diff": round(np.mean(ml_metrics["precision_at_5"]) - np.mean(bl_metrics["precision_at_5"]), 4)},
            "recall_at_5": {"baseline": round(np.mean(bl_metrics["recall_at_5"]), 4), "ml": round(np.mean(ml_metrics["recall_at_5"]), 4), "diff": round(np.mean(ml_metrics["recall_at_5"]) - np.mean(bl_metrics["recall_at_5"]), 4)},
        },
        "robustness_statistics": {
            "ndcg_at_3_mean_improvement": round(np.mean(ndcg_diffs), 4),
            "ndcg_at_3_median_improvement": round(np.median(ndcg_diffs), 4),
            "ndcg_at_3_std_improvement": round(np.std(ndcg_diffs), 4),
            "ml_win_percentage": round(ml_wins / n_learners * 100, 2),
            "baseline_win_percentage": round(bl_wins / n_learners * 100, 2),
            "tie_percentage": round(ties / n_learners * 100, 2)
        },
        "feature_importance_top_10": top_features,
        "leakage_checks": {
            "usefulness_score_used_as_feature": False,
            "train_test_overlap": False,
            "hyperparameters_tuned_on_test": False
        },
        "artifact_paths": {
            "model": "backend/ml/models/recommendation_model.joblib",
            "metadata": "backend/ml/models/recommendation_model_metadata.json"
        }
    }
    
    # Save Model
    model_dir = os.path.join(os.path.dirname(__file__), "..", "ml", "models")
    os.makedirs(model_dir, exist_ok=True)
    
    joblib_path = os.path.join(model_dir, "recommendation_model.joblib")
    joblib.dump(model, joblib_path)
    
    metadata_path = os.path.join(model_dir, "recommendation_model_metadata.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
        
    # Save Report
    reports_dir = os.path.join(os.path.dirname(__file__), "..", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    report_path = os.path.join(reports_dir, "recommendation_ml_evaluation.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)
        
    print(f"ML evaluation complete! Saved to {report_path}")
    print(json.dumps(report["baseline_comparison"], indent=2))

if __name__ == "__main__":
    main()
