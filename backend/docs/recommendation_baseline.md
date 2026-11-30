# Rule-Based Recommendation Baseline

## 1. Overview
The **Recommendation Baseline Service** is a deterministic, rule-based algorithm that ranks candidate actions for a given student without using machine learning. It serves as the baseline "null hypothesis" to prove whether future ML models add genuine predictive value to the Career Digital Twin recommendation engine.

## 2. Baseline Algorithm & Features
The baseline computes a weighted sum for each candidate action using only features known *prior* to the recommendation.

### Features Used:
- **`target_skill_gap_priority`**: Derived from the Skill Gap Engine.
- **`target_skill_gap_magnitude`**: The numerical size of the gap.
- **`difficulty_level`**: The stated difficulty of the candidate action.
- **`action_type`**: The category of intervention (e.g., `CODING_PRACTICE`).
- **CRI Components**: `coding_score`, `resume_score`, `projects_certifications_score`, `technical_score`, `interview_score`, and `overall_cri`.

### Scoring Methodology:
1. **Gap Priority**: `gap_priority * 0.4`
2. **Gap Magnitude**: `(gap_magnitude / 5.0) * 0.2`
3. **CRI Alignment**: Adds up to `0.3` if the action directly addresses the student's weakest CRI component (e.g., matching `CODING_PRACTICE` to a low `coding_score`).
4. **Difficulty Penalty**: Subtracts up to `0.3` if the action's normalized difficulty significantly exceeds the student's normalized `overall_cri`.

### Prerequisite Handling:
Because boolean prerequisites were not materialized in the initial synthetic dataset, the baseline relies on the **Difficulty Penalty** to implicitly penalize actions that are structurally too advanced for the student's current level.

## 3. Explanation Methodology
The baseline algorithm traces the conditions that triggered points (e.g., "Aligns perfectly with your coding weakness") and returns them as a transparent list of `reasons`.

## 4. Ranking Methodology
Candidate actions are scored independently for each learner. The actions are then sorted descending by `baseline_score` to produce a final 1..N ranking.

## 5. Test-Set Evaluation Methodology
The baseline was evaluated against the **test split** of the synthetic dataset (3,000 candidate actions across 200 held-out learners). 

**CRITICAL LEAKAGE PREVENTION:** The `usefulness_score` target label was strictly hidden from the baseline scoring function. It was used *only* after ranking to calculate metrics against a relevance threshold of `>= 0.6`. Metrics were calculated per-learner and then averaged.

## 6. Evaluation Results
| Metric | Score |
| :--- | :--- |
| **NDCG@3** | 0.7680 |
| **Precision@3** | 0.0683 |
| **Recall@3** | 0.9925 |
| **NDCG@5** | 0.7903 |
| **Precision@5** | 0.0430 |
| **Recall@5** | 0.9975 |

**Analysis:**
The baseline achieves excellent Recall@3 (0.9925), indicating that it successfully ranks the few highly-relevant (usefulness > 0.6) actions at the very top. However, Precision@3 is low (0.0683), which reflects the sparsity of highly-useful synthetic actions; even the top 3 recommendations frequently include actions with usefulness < 0.6. The high NDCG confirms the baseline is a strong, rational sorter. 

The future ML model will need to exceed these NDCG marks to justify its deployment.
