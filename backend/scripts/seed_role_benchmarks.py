import csv
import sys
import os

# Add backend directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.db.database import SessionLocal
from app.models.role_skill_benchmark import RoleSkillBenchmark
from app.schemas.role_skill_benchmark import RoleSkillBenchmarkCreate
from app.services.role_benchmark_service import RoleBenchmarkService
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

def seed_benchmarks(csv_file: str):
    db = SessionLocal()
    try:
        inserted = 0
        skipped = 0
        rejected = 0

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    # Convert to appropriate types, skip empty rows
                    if not row.get('domain'):
                        continue

                    # Validate required level and importance weight types/bounds via schema
                    schema_in = RoleSkillBenchmarkCreate(
                        domain=row['domain'],
                        role=row['role'],
                        skill_name=row['skill_name'],
                        skill_category=row['skill_category'],
                        required_level=float(row['required_level']) if row.get('required_level') not in [None, ''] else None,
                        importance_weight=float(row['importance_weight']) if row.get('importance_weight') not in [None, ''] else None,
                        source=row['source'],
                        source_version=row['source_version'],
                        source_reference=row.get('source_reference'),
                        source_skill_id=row.get('source_skill_id'),
                        source_occupation_id=row.get('source_occupation_id'),
                        source_occupation_title=row.get('source_occupation_title'),
                        mapping_method=row.get('mapping_method'),
                        mapping_confidence=row.get('mapping_confidence'),
                        source_skill_name=row.get('source_skill_name'),
                        source_original_value=float(row['source_original_value']) if row.get('source_original_value') else None,
                        source_original_scale=row.get('source_original_scale'),
                        source_relation_type=row.get('source_relation_type')
                    )

                    RoleBenchmarkService.create_benchmark(db, schema_in)
                    inserted += 1

                except ValidationError as e:
                    print(f"Validation error on row {row['skill_name']}: {e}")
                    rejected += 1
                except ValueError as e:
                    print(f"Value error on row {row['skill_name']}: {e}")
                    rejected += 1
                except Exception as e:
                    # Likely IntegrityError from service (HTTPException in the API service wrapper)
                    # Let's catch the specific HTTPException if used, or IntegrityError
                    # Actually RoleBenchmarkService raises HTTPException on duplicate
                    print(f"Skipping {row['skill_name']} for {row['role']} due to error: {repr(e)}")
                    skipped += 1

        print(f"Seed complete. Inserted: {inserted}, Skipped: {skipped}, Rejected: {rejected}")
    finally:
        db.close()

if __name__ == "__main__":
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'benchmarks', 'role_skill_benchmarks.csv')
    seed_benchmarks(csv_path)
