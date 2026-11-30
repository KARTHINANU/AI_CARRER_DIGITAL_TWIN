import csv
import json
import os
from normalize_benchmarks import normalize_esco_skill

from collections import defaultdict

def load_mappings(mapping_file: str) -> dict:
    with open(mapping_file, 'r') as f:
        mappings = json.load(f)
    result = defaultdict(list)
    for m in mappings:
        if m['source'] == 'ESCO':
            result[m['source_occupation_id']].append(m)
    return result

def load_skill_mappings(skill_mapping_file: str) -> dict:
    if os.path.exists(skill_mapping_file):
        with open(skill_mapping_file, 'r') as f:
            return json.load(f)
    return {}

def load_skill_labels(skills_file: str) -> dict:
    if not os.path.exists(skills_file):
        return {}
    skills = {}
    with open(skills_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            skills[row.get('conceptUri')] = row.get('preferredLabel')
    return skills

def import_esco(relations_file: str, skills_file: str, mapping_file: str, skill_mapping_file: str, output_file: str):
    if not os.path.exists(relations_file):
        print(f"Source file {relations_file} not found.")
        return

    mappings = load_mappings(mapping_file)
    skill_mappings = load_skill_mappings(skill_mapping_file)
    skill_labels = load_skill_labels(skills_file)
    intermediate_records = []

    with open(relations_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            occ_uri = row.get('occupationUri')
            if occ_uri not in mappings:
                continue
            
            skill_uri = row.get('skillUri')
            relation_type = row.get('relationType', '')
            
            req_level, imp_weight = normalize_esco_skill(relation_type)
            skill_name = skill_labels.get(skill_uri, skill_uri.split('/')[-1])
            
            for mapping in mappings[occ_uri]:
                if relation_type:
                    app_skill = skill_mappings.get(skill_name)
                    if app_skill:
                        skill_mapping_method = "EXPLICIT_SEMANTIC"
                        skill_mapping_confidence = "HIGH"
                    else:
                        app_skill = skill_name
                        skill_mapping_method = "UNMAPPED_SOURCE"
                        skill_mapping_confidence = "LOW"
    
                    intermediate_records.append({
                        'domain': mapping['application_domain'],
                        'role': mapping['application_role'],
                        'skill_name': app_skill,
                        'skill_category': 'ESCO Skill',
                        'required_level': req_level,
                        'importance_weight': imp_weight,
                        'source': 'ESCO',
                        'source_version': '1.2.1',
                        'source_reference': 'occupationSkillRelations_en.csv',
                        'source_skill_id': skill_uri,
                        'source_occupation_id': occ_uri,
                        'source_occupation_title': mapping['source_occupation_title'],
                        'mapping_method': mapping['mapping_method'],
                        'mapping_confidence': mapping['mapping_confidence'],
                        'source_skill_name': skill_name,
                        'source_original_value': None,
                        'source_original_scale': 'Categorical',
                        'source_relation_type': relation_type,
                        'skill_mapping_method': skill_mapping_method,
                        'skill_mapping_confidence': skill_mapping_confidence
                    })
                
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(intermediate_records, f, indent=2)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import_esco(
        os.path.join(base_dir, 'data', 'benchmarks', 'occupationSkillRelations_en.csv'),
        os.path.join(base_dir, 'data', 'benchmarks', 'skills_en.csv'),
        os.path.join(base_dir, 'data', 'benchmarks', 'occupation_role_mapping.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'skill_mapping.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'intermediate_esco.json')
    )
