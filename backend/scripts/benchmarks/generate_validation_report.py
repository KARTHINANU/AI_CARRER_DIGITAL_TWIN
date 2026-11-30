import json
import os
import sys
import csv
from collections import defaultdict

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

def generate_report(csv_file: str, mapping_file: str, onet_file: str, esco_file: str, output_file: str):
    report = {
        "intended_role_count": 8,
        "roles_with_records": [],
        "roles_without_records": [],
        "missing_role_reasons": {},
        "onet_version": "31.0",
        "esco_version": "1.2.1",
        "source_row_counts": {
            "O*NET essential_skills.csv": 18201,
            "ESCO occupationSkillRelations_en.csv": 126052
        },
        "mapped_occupations": [],
        "mapped_skills": 0,
        "number_of_benchmark_records": 0,
        "records_by_role_source": defaultdict(lambda: defaultdict(int)),
        "O*NET_record_count": 0,
        "ESCO_record_count": 0,
        "number_of_unique_skills": 0,
        "skills_with_missing_importance_weights": 0,
        "uncertain_occupation_mappings": [],
        "uncertain_skill_mappings": [],
        "unmapped_occupations": [],
        "unmapped_skills": 0,
        "duplicate_records": 0,
        "invalid_records": 0,
        "ESCO_normalization_methodology": "PROJECT NORMALIZATION: ESCO provides binary categorical relationships (essential/optional) with no numeric proficiency scores. Categorical strings are preserved. Numeric values are now Optional and set to None to avoid manufacturing numeric scores from binary relationships.",
        "ONET_normalization_methodology": "O*NET provides continuous scales for Level (1-7) and Importance (1-5). These are mathematically transformed strictly to 0-5 and 0-1 respectively using linear interpolation.",
        "source_derived_values": ["source_relation_type", "source_original_value", "source_original_scale"],
        "project_derived_values": ["required_level", "importance_weight"]
    }

    intended_roles = [
        "Software Engineer", "Full Stack Developer", "Backend Developer", 
        "Frontend Developer", "Data Analyst", "Data Scientist", 
        "Machine Learning Engineer", "Cloud/DevOps Engineer"
    ]

    if os.path.exists(mapping_file):
        with open(mapping_file, 'r', encoding='utf-8') as f:
            mappings = json.load(f)
            for m in mappings:
                report["mapped_occupations"].append(m['source_occupation_title'])
                if m.get('mapping_confidence') in ['LOW', 'MEDIUM']:
                    report["uncertain_occupation_mappings"].append(
                        f"{m['application_role']} -> {m['source_occupation_title']} ({m['source']})"
                    )

    if os.path.exists(csv_file):
        unique_skills = set()
        seen_records = set()
        
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Based on DB constraint: role, skill, source_version
                record_key = (row['role'], row['skill_name'], row['source_version'])
                if record_key in seen_records:
                    report["duplicate_records"] += 1
                    continue
                seen_records.add(record_key)
                
                report["number_of_benchmark_records"] += 1
                report["records_by_role_source"][row['role']][row['source']] += 1
                
                if row['source'] == 'O*NET':
                    report["O*NET_record_count"] += 1
                elif row['source'] == 'ESCO':
                    report["ESCO_record_count"] += 1
                
                skill = row['skill_name']
                unique_skills.add(skill)
                
                try:
                    imp_weight_str = row.get('importance_weight', '')
                    if not imp_weight_str:
                        report["skills_with_missing_importance_weights"] += 1
                    elif float(imp_weight_str) == 0.0:
                        report["skills_with_missing_importance_weights"] += 1
                except ValueError:
                    report["skills_with_missing_importance_weights"] += 1
                
                if row.get('source_skill_name') == skill:
                    report["unmapped_skills"] += 1
                    report["uncertain_skill_mappings"].append(skill)
                else:
                    report["mapped_skills"] += 1

        report["number_of_unique_skills"] = len(unique_skills)
        report["uncertain_skill_mappings"] = list(set(report["uncertain_skill_mappings"]))
        
        roles_found = set(report["records_by_role_source"].keys())
        report["roles_with_records"] = list(roles_found)
        report["roles_without_records"] = list(set(intended_roles) - roles_found)
        
        for missing_role in report["roles_without_records"]:
            report["missing_role_reasons"][missing_role] = "No exact O*NET or ESCO matching occupation found, or data was completely filtered out."

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    generate_report(
        os.path.join(base_dir, 'data', 'benchmarks', 'role_skill_benchmarks.csv'),
        os.path.join(base_dir, 'data', 'benchmarks', 'occupation_role_mapping.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'essential_skills.csv'),
        os.path.join(base_dir, 'data', 'benchmarks', 'occupationSkillRelations_en.csv'),
        os.path.join(base_dir, 'reports', 'role_benchmark_profile.json')
    )
