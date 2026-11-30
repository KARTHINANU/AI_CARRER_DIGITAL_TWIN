# Recommendation Candidate Generation & Roadmap Architecture (Step 4H)

## 1. Architectural Problem & Root Cause

Prior to Step 4H, the recommendation pipeline fed occupational benchmark skills directly from ESCO and O\*NET databases into the candidate action pool. For broad occupational titles like "Software Developer" (ISCO 2512), ESCO benchmarks contain cross-sector skills such as:
- *Technical drawings*
- *Engineering principles*
- *Computer programming* (generic root label)

When a learner had zero evidence in those peripheral skills, `SkillGapService` marked them as missing gaps with high severity (`priority_score = 0.8`), producing candidate actions like *"Learn technical drawings Fundamentals"*. Because `target_skill_gap_priority` constitutes 32.95% of feature importance in the trained Random Forest model, the ML model ranked these irrelevant items near the top.

The ML model's responsibility is **personalization and ranking**, not relevance filtering. Candidate action generation is the **semantic and domain relevance layer**.

```
Student Profile & Evidence
            ↓
Target Role / Domain (e.g., Software Engineer / Software Development)
            ↓
Deterministic Skill Gap Engine (ESCO / O*NET Benchmarks)
            ↓
Role Relevance & Domain Filter Layer (taxonomy.py bridge)
            ↓
Action Type Mapping & Pedagogical Sizing
            ↓
Candidate Action Deduplication
            ↓
ML Personalization & Ranking Layer (Pre-trained Random Forest)
            ↓
Top Recommendations (Ranked by predicted usefulness)
            ↓
Prerequisite-Ordered 12-Week Roadmap
```

---

## 2. Role & Domain Filtering Layer

Every candidate action must satisfy strict role/domain relevance. Instead of hardcoded one-off blacklist rules (e.g. `if role == "Software Engineer" and skill == "Technical Drawings"`), the platform enforces generic ontological verification via `backend/app/core/taxonomy.py`:

```python
def is_skill_relevant_for_role(skill_name: str, role_name: str, domain_name: Optional[str] = None) -> bool:
    """
    Validates whether a skill belongs to the expected role or domain curriculum.
    Unrelated occupational benchmark items (e.g. technical drawings, footwear design,
    crop production) are strictly rejected before entering the candidate pool.
    """
```

### Supported Roles Verified:
1. **Software Engineer** / **Software Development**: Permits DSA, OOP, DBMS, SQL, REST APIs, System Design, Git, Java, Python, Communication. Discards Technical Drawings, Engineering Principles.
2. **Frontend Developer** / **Frontend Development**: Permits JavaScript, React, HTML/CSS, TypeScript, Responsive Design, Git. Discards animal husbandry, technical drawings.
3. **Backend Developer** / **Backend Development**: Permits Java, Python, Node.js, DSA, DBMS, SQL, REST APIs, System Design. Discards civil surveying, bricklaying.
4. **Data Scientist** / **Data Science**: Permits Python, Statistics, Machine Learning, Deep Learning, SQL, Data Visualization. Discards sheet metal working, carpentry.
5. **Machine Learning Engineer** / **AI / Machine Learning**: Permits Python, Machine Learning, Deep Learning, TensorFlow, PyTorch, SQL, DSA, Docker. Discards surgical assistance, plumbing.
6. **Data Analyst** / **Data Analytics**: Permits SQL, Excel, Python, Statistics, Power BI, Data Visualization. Discards automotive repair, aviation maintenance.

---

## 3. Skill Normalization

Candidate actions, benchmark databases, and student evidence often employ divergent naming conventions. `taxonomy.py` provides `normalize_skill()` backed by `CANONICAL_SKILL_SYNONYMS` and an $O(1)$ reverse lookup map (`_SYNONYM_LOOKUP`):

- `"data structures and algorithms"`, `"data structures & algorithms"`, `"algorithmic problem solving"` $\to$ `"DSA"`
- `"object oriented programming"`, `"object-oriented programming paradigm"`, `"ood"` $\to$ `"OOP"`
- `"database management systems"`, `"relational databases"`, `"rdbms"` $\to$ `"DBMS"`
- `"representational state transfer"`, `"restful api"`, `"web services"` $\to$ `"REST APIs"`
- `"system design"`, `"system architecture"`, `"distributed systems"` $\to$ `"System Design"`
- `"machine learning"`, `"ml"`, `"data mining"`, `"predictive modeling"` $\to$ `"Machine Learning"`
- `"artificial intelligence"`, `"ai"`, `"applied ai"` $\to$ `"Artificial Intelligence"`

---

## 4. Action-Type Mapping

Skill gaps represent *what is insufficiently demonstrated*; candidate actions represent *what the student can do to address it*. The system maps gaps to actionable types based on pedagogical affordances:

| Nature of Gap | Target Skill Category | Generated Action Type | Example Action Title |
| :--- | :--- | :--- | :--- |
| **Algorithmic / Coding Gap** | Programming, DSA, SQL | `CODING_PRACTICE` | *"Solve Algorithmic Problem-Solving Track in DSA"* |
| **Conceptual / System Gap** | Architecture, OOP, DBMS, System Design | `SKILL_LEARNING` | *"Master Object-Oriented Programming & Design Patterns"* |
| **Applied Integration Gap** | REST APIs, React, Node.js, High Magnitude Gaps | `PROJECT` | *"Build and Deploy a Production-Ready RESTful API Service"* |
| **Resume Articulation Gap** | Resume Score $< 70$, Missing Projects | `RESUME_IMPROVEMENT` | *"Optimize Resume ATS Keyword Alignment and Impact Metrics"* |
| **Communication / Interview** | Communication, Interview $< 60$ | `SKILL_LEARNING` | *"Practice Structured Technical Communication & STAR Interview Delivery"* |

---

## 5. Candidate Deduplication & Pool Sizing

1. **Deduplication Identity:** Candidates are deduplicated by `(normalized_skill, action_type)` tuple. Near-duplicate actions (e.g., "Learn DSA Basics", "Learn DSA Fundamentals") cannot appear concurrently.
2. **Compact Candidate Pool:** For each learner, candidate generation inspects active benchmark gaps (filtered by relevance) plus essential domain curriculum competencies.
3. **Fewer-than-Three Guarantee:** If a learner possesses only 1 or 2 genuine gaps, the system returns only those genuinely relevant recommendations without padding the result with arbitrary or synthetic filler actions.

---

## 6. ML Ranking Boundary & Feature Schema Compatibility

The pre-trained Random Forest model (`recommendation_model.joblib`) was **not retrained** and remains completely untouched.

The ML model ranks candidates using the 19 features documented in `recommendation_model_metadata.json`:
1. `overall_cri`
2. `technical_score`
3. `resume_score`
4. `coding_score`
5. `interview_score`
6. `projects_certifications_score`
7. `total_high_priority_gaps`
8. `num_relevant_projects`
9. `target_skill_gap_priority`
10. `target_skill_gap_magnitude`
11. `difficulty_level`
12. `estimated_effort_hours`
13. `action_type_CODING_PRACTICE`
14. `action_type_PROJECT`
15. `action_type_RESUME_IMPROVEMENT`
16. `action_type_SKILL_LEARNING`
17. `action_type_CERTIFICATION`
18. `action_type_INTERVIEW_PRACTICE`
19. `interaction_coding` / `interaction_resume` / `interaction_tech` / `interaction_proj`

The output is the unscaled `predicted_score` (predicted usefulness). Post-prediction boosting is prohibited; sorting is strictly descending by `predicted_score`.

---

## 7. Roadmap Generation & Prerequisite Ordering

The previous client implementation filled unused weeks by repeating the generic fallback `"Portfolio project / mock interview practice"` across multiple 2-week blocks.

Step 4H introduces structured roadmap synthesis via `RecommendationMLService.generate_roadmap()`:
- **Prerequisite Sequence:** Foundations (`SKILL_LEARNING`) $\to$ Practical Drills (`CODING_PRACTICE`) $\to$ Capstone Deliverable (`PROJECT`) $\to$ Synthesis & Interview Mock (`SYNTHESIS`).
- **12-Week Allocation:**
  - **Weeks 1–4:** Core Foundations & Mental Models (e.g. Master OOP Principles)
  - **Weeks 5–8:** Applied Fluency & Advanced Workflows (e.g. DBMS Schema Design & Optimization)
  - **Weeks 9–10:** Capstone Implementation (e.g. Production-Ready REST API Service)
  - **Weeks 11–12:** Synthesis, Portfolio Polish & Target Role Mock Technical Evaluation
- **No False Outcome Claims:** The roadmap is presented as a *"Suggested 12-week learning roadmap"* rather than promising guaranteed employment outcomes.

---

## 8. Frontend Integration Updates

In `main.html`:
- Card layout renders `#rank`, `title`, `action_type`, `supporting_gap`, `priority`, `predicted_score` (`predicted usefulness`), and evidence-based `reason`.
- Roadmap dynamically renders the structured `roadmap` response from the backend API.
- Grid layout uses flexible auto-fit columns (`grid-template-columns: repeat(auto-fit, minmax(170px, 1fr))`) to adapt gracefully across screen widths and step counts.

---

## 9. Constraints & Invariants Preserved

- **Random Forest Model:** Unmodified (`recommendation_model.joblib` byte-identical).
- **Synthetic Dataset:** Unmodified.
- **CRI Engine & Weights:** Unmodified.
- **ESCO / O\*NET Source Data:** Unmodified.
- **SkillGapService Scoring:** Unmodified.
- **Step 4C Baseline Comparison:** Unmodified.
- **Test Suite Status:** 152 passed (23 new unit & regression tests, 0 regressions).
