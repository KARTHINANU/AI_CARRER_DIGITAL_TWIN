import os
import csv
import json
import uuid
import random
import numpy as np
from datetime import datetime
from collections import defaultdict
import math

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

ROLES = ["Software Engineer", "Frontend Developer", "Backend Developer", "Data Scientist", "Machine Learning Engineer", "Data Analyst"]
DOMAINS = {"Software Engineer": "IT", "Frontend Developer": "IT", "Backend Developer": "IT", "Data Scientist": "Data", "Machine Learning Engineer": "Data", "Data Analyst": "Data"}

# Mock skills just to make the actions realistic
SKILL_POOL = {
    "Software Engineer": ["Python", "Java", "Docker", "Git", "REST APIs", "SQL", "Agile", "System Design"],
    "Frontend Developer": ["HTML", "CSS", "JavaScript", "React", "TypeScript", "Webpack", "UI/UX", "Git"],
    "Backend Developer": ["Python", "Java", "Node.js", "SQL", "PostgreSQL", "Docker", "Kubernetes", "Redis"],
    "Data Scientist": ["Python", "Pandas", "Scikit-Learn", "SQL", "Machine Learning", "Statistics", "A/B Testing", "Data Visualization"],
    "Machine Learning Engineer": ["Python", "TensorFlow", "PyTorch", "Docker", "Model Deployment", "MLOps", "Git", "SQL"],
    "Data Analyst": ["SQL", "Excel", "Tableau", "PowerBI", "Python", "Data Cleaning", "Statistics", "Communication"]
}

ACTION_TYPES = ["SKILL_LEARNING", "CODING_PRACTICE", "PROJECT", "CERTIFICATION", "RESUME_IMPROVEMENT"]

def generate_learner_profile():
    role = random.choice(ROLES)
    domain = DOMAINS[role]
    
    # Generate somewhat correlated scores
    base_competency = random.uniform(30, 90)
    
    # Add random noise to components
    def noisy_score(base):
        return max(0, min(100, base + random.uniform(-20, 20)))
        
    T = noisy_score(base_competency)
    R = noisy_score(base_competency)
    C = noisy_score(base_competency)
    I = noisy_score(base_competency)
    P = noisy_score(base_competency)
    
    # Weighted CRI
    overall_cri = (T * 0.3) + (R * 0.2) + (C * 0.3) + (I * 0.1) + (P * 0.1)
    
    return {
        "student_id": str(uuid.uuid4()),
        "target_domain": domain,
        "target_role": role,
        "overall_cri": overall_cri,
        "technical_score": T,
        "resume_score": R,
        "coding_score": C,
        "interview_score": I,
        "projects_certifications_score": P,
        "num_relevant_projects": random.randint(0, 5),
        "has_relevant_certification": random.random() > 0.7,
        "years_experience_inferred": random.uniform(0, 5),
        "total_high_priority_gaps": random.randint(0, 10),
        "total_competency_gaps": random.randint(0, 15),
        "total_optional_gaps": random.randint(0, 10),
        "base_competency": base_competency
    }

def generate_utility(student, action, gap):
    # This simulates a complex utility structure that the ML model will try to learn
    
    # 1. Base Priority
    utility = gap['gap_priority'] * 0.4
    
    # 2. Learner Momentum / Action Type Alignment
    # E.g. If it's CODING_PRACTICE and coding_score is low, higher utility
    if action['action_type'] == "CODING_PRACTICE":
        utility += ((100 - student['coding_score']) / 100) * 0.3
    elif action['action_type'] == "RESUME_IMPROVEMENT":
        utility += ((100 - student['resume_score']) / 100) * 0.3
    elif action['action_type'] == "PROJECT":
        if student['num_relevant_projects'] == 0:
            utility += 0.2
        utility += ((100 - student['projects_certifications_score']) / 100) * 0.2
    elif action['action_type'] == "SKILL_LEARNING":
        utility += (gap['gap_magnitude'] / 5.0) * 0.3 # magnitude is usually max 5.0
        
    # 3. Difficulty penalty
    # If difficulty is high but student CRI is low, they might fail it
    difficulty_ratio = action['difficulty_level'] / 5.0
    competency_ratio = student['overall_cri'] / 100.0
    if difficulty_ratio > competency_ratio + 0.2:
        utility -= 0.2 # Penalty for being too hard
        
    # 4. Prerequisite Penalty
    # We randomly say some prerequisites aren't met
    prerequisites_met = random.random() > 0.2 # 80% chance met
    if not prerequisites_met:
        utility *= 0.1 # Severe penalty
        
    # 5. Noise
    noise = np.random.normal(0, 0.05)
    utility += noise
    
    # 6. Clip between 0 and 1
    return max(0.0, min(1.0, utility))

def main():
    NUM_STUDENTS = 2000
    ACTIONS_PER_STUDENT = 15
    
    students = [generate_learner_profile() for _ in range(NUM_STUDENTS)]
    
    dataset = []
    
    for student in students:
        available_skills = SKILL_POOL[student["target_role"]]
        for _ in range(ACTIONS_PER_STUDENT):
            skill = random.choice(available_skills)
            
            # Gap context
            gap = {
                "skill_name": skill,
                "gap_magnitude": random.uniform(0.1, 5.0),
                "gap_priority": random.uniform(0.1, 1.0),
                "required_level": random.uniform(1.0, 5.0),
            }
            gap["student_level"] = max(0, gap["required_level"] - gap["gap_magnitude"])
            
            # Action
            action = {
                "action_id": str(uuid.uuid4()),
                "action_type": random.choice(ACTION_TYPES),
                "skill_name": skill,
                "target_role": student["target_role"],
                "difficulty_level": random.randint(1, 5),
                "estimated_effort_hours": random.uniform(1, 40)
            }
            
            usefulness = generate_utility(student, action, gap)
            
            row = {
                "sample_id": str(uuid.uuid4()),
                "student_id": student["student_id"],
                
                # Student Features
                "target_domain": student["target_domain"],
                "target_role": student["target_role"],
                "overall_cri": round(student["overall_cri"], 2),
                "technical_score": round(student["technical_score"], 2),
                "resume_score": round(student["resume_score"], 2),
                "coding_score": round(student["coding_score"], 2),
                "interview_score": round(student["interview_score"], 2),
                "projects_certifications_score": round(student["projects_certifications_score"], 2),
                "total_high_priority_gaps": student["total_high_priority_gaps"],
                "total_competency_gaps": student["total_competency_gaps"],
                "total_optional_gaps": student["total_optional_gaps"],
                "num_relevant_projects": student["num_relevant_projects"],
                "has_relevant_certification": student["has_relevant_certification"],
                "years_experience_inferred": round(student["years_experience_inferred"], 2),
                
                # Gap Features
                "target_skill_name": gap["skill_name"],
                "target_skill_required_level": round(gap["required_level"], 2),
                "target_skill_student_level": round(gap["student_level"], 2),
                "target_skill_gap_magnitude": round(gap["gap_magnitude"], 2),
                "target_skill_gap_priority": round(gap["gap_priority"], 2),
                
                # Action Features
                "action_id": action["action_id"],
                "action_type": action["action_type"],
                "difficulty_level": action["difficulty_level"],
                "estimated_effort_hours": round(action["estimated_effort_hours"], 2),
                
                # Label
                "usefulness_score": round(usefulness, 4)
            }
            dataset.append(row)

    # Validation Checks
    assert len(dataset) == NUM_STUDENTS * ACTIONS_PER_STUDENT
    assert all(0.0 <= r["usefulness_score"] <= 1.0 for r in dataset)
    
    # Train / Val / Test Split by Student ID
    unique_students = list(set([r["student_id"] for r in dataset]))
    random.shuffle(unique_students)
    
    n_train = int(len(unique_students) * 0.8)
    n_val = int(len(unique_students) * 0.1)
    
    train_students = set(unique_students[:n_train])
    val_students = set(unique_students[n_train:n_train+n_val])
    test_students = set(unique_students[n_train+n_val:])
    
    for row in dataset:
        if row["student_id"] in train_students:
            row["split"] = "train"
        elif row["student_id"] in val_students:
            row["split"] = "val"
        else:
            row["split"] = "test"
            
    # Save
    out_dir = os.path.join(os.path.dirname(__file__), "..", "data", "recommendation")
    os.makedirs(out_dir, exist_ok=True)
    
    csv_path = os.path.join(out_dir, "recommendation_dataset.csv")
    keys = dataset[0].keys()
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(dataset)
        
    # Profile metadata
    profile = {
        "dataset_name": "Synthetic Recommendation Dataset",
        "description": "Controlled synthetic learner-action dataset for initial ML development.",
        "num_students": NUM_STUDENTS,
        "num_rows": len(dataset),
        "split_counts": {
            "train": sum(1 for r in dataset if r["split"] == "train"),
            "val": sum(1 for r in dataset if r["split"] == "val"),
            "test": sum(1 for r in dataset if r["split"] == "test")
        },
        "student_split_counts": {
            "train": len(train_students),
            "val": len(val_students),
            "test": len(test_students)
        },
        "roles_represented": ROLES,
        "action_types": ACTION_TYPES,
        "features": list(keys),
        "generated_at": datetime.utcnow().isoformat(),
        "random_seed": SEED,
        "leakage_checks": {
            "train_test_overlap": len(train_students.intersection(test_students)) == 0,
            "train_val_overlap": len(train_students.intersection(val_students)) == 0,
            "usefulness_bounds_valid": all(0.0 <= r["usefulness_score"] <= 1.0 for r in dataset),
            "no_duplicate_rows": len(dataset) == len({r["sample_id"] for r in dataset})
        }
    }
    
    profile_path = os.path.join(out_dir, "recommendation_dataset_profile.json")
    with open(profile_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=4)
        
    print(f"Dataset generated successfully at {csv_path}")
    print(f"Profile saved to {profile_path}")

if __name__ == "__main__":
    main()
