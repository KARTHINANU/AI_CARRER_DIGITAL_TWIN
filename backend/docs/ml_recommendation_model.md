# ML Recommendation Model: Training and Evaluation

## 1. Problem Formulation
The recommendation task was framed as a supervised Personal Ranking problem. The ML model predicts a continuous `usefulness_score` for every candidate action presented to a learner. The actions are then sorted by their predicted usefulness to form a personalized top-K ranking, shifting away from a naive, unprioritized skill-gap dump.

## 2. Model Choice
A **Random Forest Regressor** (100 estimators, max depth 15) was chosen as the inaugural model. As a robust, tree-based tabular model, it naturally captures the non-linear interactions (e.g., between student weakness and action difficulty) intrinsic to our synthetic utility function without requiring exhaustive manual feature crossing.

## 3. Feature Engineering
The model learns from the exact feature schema defined in Step 4A, grouped conceptually into:
- **Student Baseline Features:** `overall_cri` and its individual components (`coding_score`, `technical_score`, etc.).
- **Action Metadata:** `difficulty_level`, `estimated_effort_hours`.
- **Gap Aggregates:** `target_skill_gap_priority`, `target_skill_gap_magnitude`.
- **Explicit Interactions:** Hardcoded interaction combinations matching specific action types to corresponding CRI weaknesses (e.g., `interaction_coding = (100 - coding_score) if CODING_PRACTICE`).

## 4. Preprocessing
A Scikit-Learn `Pipeline` was utilized. Numerical features were passed through a `StandardScaler`, while categorical variables (`target_domain`, `target_role`, `action_type`) were encoded using `OneHotEncoder(handle_unknown='ignore')`.

## 5. Training Split & Validation Strategy
Data leakage was rigorously prevented by splitting purely on `student_id`.
- **Train:** 1,600 learners (24,000 rows)
- **Validation:** 200 learners (3,000 rows) - Used strictly for evaluating continuous metrics (MAE, RMSE).
- **Test:** 200 learners (3,000 rows) - Kept entirely isolated until final ranking evaluation. 
- Hyperparameters were chosen statically; the test set was absolutely excluded from tuning.

## 6. Test Evaluation (Regression)
On the validation set, the model achieved:
- **MAE:** 0.0879
- **RMSE:** 0.1208
- **R²:** 0.4729

## 7. Ranking Evaluation & Baseline Comparison
The primary objective was ranking evaluation on the 200 held-out **Test** learners using NDCG and Precision.

| Metric | Rule Baseline | ML Model | Difference |
| :--- | :--- | :--- | :--- |
| **NDCG@3** | 0.7680 | **0.8091** | +0.0412 |
| **Precision@3** | 0.0683 | **0.0700** | +0.0017 |
| **Recall@3** | 0.9925 | **0.9950** | +0.0025 |
| **NDCG@5** | 0.7903 | **0.8214** | +0.0310 |

## 8. Robustness / Statistical Breakdown
The ML model proved consistently superior at the per-learner level:
- **Mean NDCG@3 Improvement:** +0.0412
- **Median NDCG@3 Improvement:** +0.0305
- **ML Model Wins:** 60.5% of learners
- **Rule Baseline Wins:** 30.0% of learners
- **Ties:** 9.5%

*Conclusion: The ML model achieves a modest but consistent improvement over the expertly-designed deterministic baseline.*

## 9. Feature Importance
The top 5 most influential features utilized by the Random Forest were:
1. `target_skill_gap_priority` (32.9%)
2. `difficulty_level` (13.6%)
3. `overall_cri` (7.8%)
4. `action_type_CERTIFICATION` (6.9%)
5. `target_skill_gap_magnitude` (6.3%)

**Important Distinction:** This is statistical *feature importance*, not *causal importance*. Adjusting a student's `difficulty_level` artificially does not mathematically guarantee a better recommendation; it simply reflects the nodes the trees relied heavily on to minimize MSE.

## 10. Synthetic-Data Limitation
**Disclaimer:** Because the model was trained on synthetic `usefulness_scores`, its success here merely proves that it has successfully reverse-engineered the complex utility simulator generating those labels. 

## 11. Future Real-User Validation
The model must eventually be retrained substituting the synthetic labels with explicit human feedback (thumbs up/down) or implicit outcome tracking (click-through rates and longitudinal CRI uplift).
