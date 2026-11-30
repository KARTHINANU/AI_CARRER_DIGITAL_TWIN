# ML Recommendation Engine: Problem Formulation

## 1. Problem Formulation

The system currently evaluates a student's profile across five dimensions (Resume, Technical Quiz, Coding/SQL, Interview, Projects/Certs) and calculates a Career Readiness Index (CRI). It then contrasts this profile with O*NET and ESCO benchmarks to generate a deterministic list of Skill Gaps.

Rather than dumping all 20+ skill gaps on the student, we formulate the recommendation task as a **Personalized Ranking Problem**. 

The ML model will estimate a scoring function:
`RecommendationScore(student_state, candidate_action) -> [0, 1]`

This score indicates the utility or priority of recommending that specific action to that specific student. The top $K$ actions are then selected for the student's personalized roadmap.

### Components
*   **A. Input:** The student's current context (CRI scores, benchmark role, evidence footprint).
*   **B. Candidate Action:** An intervention (e.g., learn Docker, practice SQL, do a React project).
*   **C. Features:** A combined vector representing the student, the action, and the intersection between them (e.g., skill gap magnitude).
*   **D. Target/Label:** A usefulness score representing the expected value of taking that action.
*   **E. Ranking Objective:** Order candidate actions such that the most critical, achievable, and impactful actions appear first.
*   **F. Baseline:** A deterministic, rule-based sorter using Priority Score and Gap Magnitude.
*   **G. Evaluation Metrics:** NDCG@K, Precision@K, Recall@K.
*   **H. Avoiding Data Leakage:** Ensure test sets simulate future states without leaking labels, and isolate training synthetic profiles from evaluation profiles.
*   **I. Synthetic-data Limitations:** If the label is built via rules, the ML model just learns the rules.
*   **J. Future Real-User Validation:** Ultimately evaluated via A/B testing user engagement (click-through rates on roadmap items) and CRI lift over time.

---

## 2. Student Feature Vector

The model uses only data currently available in the system.

### A. Target Role Context
*   **`target_domain` / `target_role`:** Direct categorical features. Highly relevant as certain roles (e.g. Data Scientist) favor algorithmic interventions more than others. (Exists in Profile). *Risk of Leakage: Low.*

### B. CRI and Component Scores
*   **`overall_cri`, `technical_score`, `resume_score`, `coding_score`, `interview_score`, `projects_certifications_score`:** Continuous variables [0-100]. Useful to route students. If `coding_score` is 20/100, the model should prioritize coding practice over resume formatting. (Exists in CRI Engine). *Risk of Leakage: Low.*

### C. Skill Gap Context
*   **`gap_type`, `severity`, `priority_score`, `gap_magnitude`, `evidence_present`:** Direct metadata about the gap being addressed. The model learns how much weight to put on "High Severity" vs "Missing Evidence". (Exists in Skill Gap Engine). *Risk of Leakage: High if Priority Score is perfectly correlated with the target label.*

### D. Student Evidence
*   **`num_relevant_projects`, `has_relevant_certification`:** Indicates historical momentum. If a student has zero projects, a "Project" action is highly useful. (Exists in Resume Extractor). *Risk of Leakage: Low.*

---

## 3. Candidate Action Space

An action represents a granular intervention. 

### Schema structure:
*   **`action_id`**: Unique identifier.
*   **`action_type`**: Categorical (`SKILL_LEARNING`, `CODING_PRACTICE`, `SQL_PRACTICE`, `PROJECT`, `CERTIFICATION`, `RESUME_IMPROVEMENT`, `INTERVIEW_PRACTICE`).
*   **`skill_name`**: The target ESCO/O*NET skill being addressed (if applicable).
*   **`difficulty_level`**: 1-5 scale.
*   **`estimated_effort_hours`**: Expected duration.
*   **`prerequisite_skills`**: List of skills needed before taking this action.

Actions connect to Skill Gaps via the `skill_name` field. When generating candidate actions, the engine first fetches the student's gaps, then retrieves the catalogue of actions that address those gaps.

---

## 4. Training Label Design

A trivial rule (e.g., `IF priority_score > 0.8 THEN label = 1.0`) must be avoided. The model would just learn to replicate the deterministic `SkillGapService`.

### Target Construction Approaches:
1.  **Expert-Labelled:** Domain experts rank interventions for 100 benchmark student profiles. (Expensive, but high quality).
2.  **User Feedback (Future):** Implicit (student clicks/completes the action) and Explicit (student thumbs-up the recommendation).
3.  **Historical Outcomes (Future):** Measuring the delta in CRI before and after the action. 
4.  **Controlled Synthetic Learner Outcomes:** Simulating outcomes using a noisy utility function. 

**Proposed Label:** `usefulness_score` (Continuous 0.0 to 1.0). 
For the synthetic dataset, it will be modeled as a function of:
`Base Gap Priority * Learner Momentum * Assessment Deficits * Non-linear difficulty penalty + Gaussian Noise`.

---

## 5. Synthetic Data Design (Plan)

To bootstrap the ML model before having 1,000s of real users, we will generate synthetic profiles.

**Important Disclaimer:** *These synthetic records are for initial model development and are not presented as real student data.*

**Generator Design:**
1.  Sample a target role and randomize base competency levels across the 5 CRI dimensions.
2.  Simulate a deterministic skill gap extraction.
3.  Generate the Candidate Actions list.
4.  Apply the simulated Utility Function (which calculates the "true" usefulness incorporating non-linear constraints like prerequisite failure, high difficulty penalties for low CRI students, etc.) to assign the target label.

**Limitation:** The model's intelligence is strictly bounded by the complexity of the synthetic utility function. It will not capture un-modeled human behaviors (like fatigue or interface preferences).

---

## 6. Rule-Based Baseline

A deterministic baseline is required to prove that ML adds value.

**Baseline Logic (The "Greedy Gap" strategy):**
1. Fetch all skill gaps for the student.
2. Filter out gaps where prerequisites are not met (using a simulated knowledge graph).
3. Sort descending by `priority_score` (from `SkillGapService`).
4. If priority scores are tied, sort by `gap_magnitude`.
5. Map the top gaps to their corresponding default actions.

---

## 7. Evaluation Metrics

Because this is a ranking task, traditional classification metrics (Accuracy, F1) are meaningless. We will use:

*   **NDCG@K (Normalized Discounted Cumulative Gain):** Measures ranking quality, heavily penalizing models that put highly useful actions at the bottom.
*   **Precision@K:** Proportion of the top K recommendations that are highly relevant (e.g., usefulness > 0.7).
*   **Recall@K:** Proportion of all highly relevant actions that were successfully placed in the top K.
*   **Hit Rate@K:** Does at least one "must-do" critical action appear in the top K?

We will evaluate at **K = 3** and **K = 5**.

---

## 8. Data Leakage Analysis

*   **Circularity:** If `priority_score` is used both as an input feature AND is heavily weighted in the synthetic target generation, the model will just memorize `label ≈ priority_score`. Noise and interactions (e.g., difficulty penalties) must dominate the synthetic label.
*   **Train/Test Split:** Must be split by `student_id`. A single student's actions cannot be split across training and testing, otherwise the model memorizes the student's specific footprint.
*   **Future Outcomes:** The model must only see state $T_0$ when predicting the usefulness of actions at $T_0$.

---

## 9. Research Experiment Design

**Research Question:** *"Can a personalized ML-based recommendation model improve recommendation ranking compared with a deterministic skill-gap-based baseline?"*

**Experiment 1 (Baseline):** 
Execute the Rule-Based Baseline on the test set of synthetic profiles. Record NDCG@3, Precision@3, NDCG@5, Precision@5.

**Experiment 2 (ML Model):**
Train a Learning-to-Rank model (e.g., XGBoost Ranker or pairwise DNN) on the training set. Evaluate on the exact same test set. Record NDCG@3, Precision@3, NDCG@5, Precision@5.

Measure the delta in NDCG to prove value.
