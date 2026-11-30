import json
import os
import sys
from pathlib import Path

# Add backend directory to path
base_dir = Path(__file__).parent.parent
sys.path.append(str(base_dir))

from app.db.database import SessionLocal
from app.models.cri_weight_set import CRIWeightSet

def seed_weights():
    report_path = base_dir / 'reports' / 'cri_weight_analysis.json'
    if not report_path.exists():
        print(f"Report not found at {report_path}")
        return

    with open(report_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    db = SessionLocal()
    try:
        # Mark all existing as inactive
        existing = db.query(CRIWeightSet).filter(CRIWeightSet.is_active == True).all()
        for e in existing:
            e.is_active = False
        
        # Check if this version exists
        version = f"v1.0.0-survey-{data['response_count']}"
        existing_version = db.query(CRIWeightSet).filter(CRIWeightSet.version == version).first()
        
        if existing_version:
            print(f"Version {version} already exists. Setting it to active.")
            existing_version.is_active = True
        else:
            print(f"Creating new weight set {version}...")
            new_weight_set = CRIWeightSet(
                version=version,
                technical_weight=data['weights']['T'],
                resume_weight=data['weights']['R'],
                coding_weight=data['weights']['C'],
                interview_communication_weight=data['weights']['I'],
                projects_certification_weight=data['weights']['P'],
                technical_average=data['means']['T'],
                resume_average=data['means']['R'],
                coding_average=data['means']['C'],
                interview_communication_average=data['means']['I'],
                projects_certification_average=data['means']['P'],
                respondent_count=data['response_count'],
                collective_measure_average=data['validation_mean'],
                source=f"CRI stakeholder survey — {data['response_count']} responses",
                is_active=True
            )
            db.add(new_weight_set)
        
        db.commit()
        print("Weights successfully seeded.")
        
    finally:
        db.close()

if __name__ == '__main__':
    seed_weights()
