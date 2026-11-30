import csv
import json
import os
from normalize_benchmarks import normalize_onet_level, normalize_onet_importance

from collections import defaultdict

def load_mappings(mapping_file: str) -> dict:
    with open(mapping_file, 'r') as f:
        mappings = json.load(f)
    result = defaultdict(list)
    for m in mappings:
        if m['source'] == 'O*NET':
            result[m['source_occupation_id']].append(m)
    return result

def load_skill_mappings(skill_mapping_file: str) -> dict:
    if os.path.exists(skill_mapping_file):
        with open(skill_mapping_file, 'r') as f:
            return json.load(f)
    return {}

def import_onet(onet_skills_file: str, mapping_file: str, skill_mapping_file: str, output_file: str):
    if not os.path.exists(onet_skills_file):
        print(f"Source file {onet_skills_file} not found.")
        return

    mappings = load_mappings(mapping_file)
    skill_mappings = load_skill_mappings(skill_mapping_file)
    intermediate_records = []
    
    aggregated = {}

    with open(onet_skills_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            soc_code = row.get('O*NET-SOC Code')
            if soc_code not in mappings:
                continue
            
            skill_id = row.get('Element ID')
            skill_name = row.get('Element Name')
            scale = row.get('Scale ID')
            try:
                data_value = float(row.get('Data Value', 0))
            except ValueError:
                continue
                
            key = (soc_code, skill_id, skill_name)
            if key not in aggregated:
                aggregated[key] = {'level': 0.0, 'importance': 0.0}
                
            if scale == 'LV':
                aggregated[key]['level'] = data_value
            elif scale == 'IM':
                aggregated[key]['importance'] = data_value

    for (soc_code, skill_id, skill_name), data in aggregated.items():
        for mapping in mappings[soc_code]:
            req_level = normalize_onet_level(data['level'])
            imp_weight = normalize_onet_importance(data['importance'])
            
            if req_level > 0 or imp_weight > 0:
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
                    'skill_category': 'O*NET Skill',
                    'required_level': req_level,
                    'importance_weight': imp_weight,
                    'source': 'O*NET',
                    'source_version': '31.0',
                    'source_reference': 'essential_skills.csv',
                    'source_skill_id': skill_id,
                    'source_occupation_id': soc_code,
                    'source_occupation_title': mapping['source_occupation_title'],
                    'mapping_method': mapping['mapping_method'],
                    'mapping_confidence': mapping['mapping_confidence'],
                    'source_skill_name': skill_name,
                    'source_original_value': data['level'] if data['level'] > 0 else data['importance'],
                    'source_original_scale': 'LV/IM',
                    'source_relation_type': 'essential' if data['importance'] > 3.0 else 'related',
                    'skill_mapping_method': skill_mapping_method,
                    'skill_mapping_confidence': skill_mapping_confidence
                })
            
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(intermediate_records, f, indent=2)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import_onet(
        os.path.join(base_dir, 'data', 'benchmarks', 'essential_skills.csv'),
        os.path.join(base_dir, 'data', 'benchmarks', 'occupation_role_mapping.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'skill_mapping.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'intermediate_onet.json')
    )
