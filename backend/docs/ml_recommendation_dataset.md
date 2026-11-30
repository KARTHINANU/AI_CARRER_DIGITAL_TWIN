# ML Recommendation Dataset Documentation

## 1. Purpose
This dataset is designed to bootstrap the machine learning recommendation engine for the AI Career Digital Twin. It provides a structured foundation for building, training, and evaluating a personalized Learning-to-Rank model that prioritizes actionable skill gaps.

## 2. Synthetic-Data Disclaimer
**IMPORTANT:** This is a controlled synthetic learner-action dataset for initial ML development. It must NEVER be represented as real student data, real placement data, or historical industry outcomes. It is solely designed to mimic the structural output of the deterministic Career Readiness Index (CRI) and Skill Gap engines under controlled experimental conditions.

## 3. Number of Learners
Total Synthetic Learners: 2,000

## 4. Number of Student-Action Pairs
Total Rows (Samples): 30,000 (15 generated candidate actions per learner)

## 5. Roles/Domains Represented
The dataset samples from standard IT and Data domains:
- Software Engineer (IT)
- Frontend Developer (IT)
- Backend Developer (IT)
- Data Scientist (Data)
- Machine Learning Engineer (Data)
- Data Analyst (Data)

## 6. Feature Groups
The dataset encodes context into flat rows for the ML model:
- **Student Profile:** `target_domain`, `target_role`
- **Readiness Context (CRI):** `overall_cri`, `technical_score`, `resume_score`, `coding_score`, `interview_score`, `projects_certifications_score`
- **Student Evidence:** `num_relevant_projects`, `has_relevant_certification`, `years_experience_inferred`
- **Gap Aggregates:** `total_high_priority_gaps`, `total_competency_gaps`, `total_optional_gaps`
- **Action-Specific Gap Data:** `target_skill_name`, `target_skill_required_level`, `target_skill_student_level`, `target_skill_gap_magnitude`, `target_skill_gap_priority`
- **Action Metadata:** `action_id`, `action_type`, `difficulty_level`, `estimated_effort_hours`

## 7. Candidate Action Types
Generated interventions map to specific types:
- `SKILL_LEARNING`
- `CODING_PRACTICE`
- `PROJECT`
- `CERTIFICATION`
- `RESUME_IMPROVEMENT`

## 8. Utility / Label-Generation Methodology
To prevent the model from trivially learning a deterministic rule (e.g., Target = Priority Score), the `usefulness_score` is generated via a complex utility function:
1. **Base Priority:** Weighted heavily by the gap's inherent severity.
2. **Momentum Alignment:** Synergizes action types with CRI weaknesses (e.g., low `coding_score` drastically increases the utility of `CODING_PRACTICE`).
3. **Difficulty Penalty:** Decreases utility if the action's difficulty significantly outpaces the student's overall CRI capability.
4. **Prerequisite Penalty:** Stochastically simulates missing prerequisite skills, triggering a severe utility penalty.
5. **Noise:** Injects normal Gaussian noise (`N(0, 0.05)`) to mimic unobserved variables and human variability.

## 9. Random Seed
Fixed Seed: `42` (for reproducibility in both generation and splitting).

## 10. Train/Validation/Test Split
Split is explicitly constrained by `student_id` to prevent data leakage.
- **Train:** 1,600 learners (80% / 24,000 rows)
- **Validation:** 200 learners (10% / 3,000 rows)
- **Test:** 200 learners (10% / 3,000 rows)

## 11. Leakage Prevention
- Student profiles are strictly isolated across splits. A student in the test set has NO candidate actions present in the training set.
- The `usefulness_score` is not perfectly correlated with any single input feature due to the interacting utility functions and stochastic noise components.

## 12. Limitations
Because the target is synthetically generated, the ML model will initially learn the simulated utility structure rather than real-world human recommendation preferences. If the utility function fails to model a critical dimension (e.g., student fatigue), the model will remain blind to it.

## 13. Future Real-World Validation Strategy
As the platform scales, synthetic usefulness labels will be replaced by:
1. **Implicit Feedback:** Click-through rates on roadmap items.
2. **Explicit Feedback:** User ratings (thumbs up/down) on recommendations.
3. **Outcome Tracking:** Long-term delta in CRI scores after completing a recommended action.

---
*Note: O*NET/ESCO role requirements and project taxonomies act as real-world SOURCE DATA, while the learner profiles and usefulness outcomes are GENERATED DATA.*
