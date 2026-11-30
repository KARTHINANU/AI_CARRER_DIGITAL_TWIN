import json
import csv
import os

def build_canonical(onet_file: str, esco_file: str, output_csv: str):
    records = []
    
    if os.path.exists(onet_file):
        with open(onet_file, 'r', encoding='utf-8') as f:
            records.extend(json.load(f))
            
    if os.path.exists(esco_file):
        with open(esco_file, 'r', encoding='utf-8') as f:
            records.extend(json.load(f))

    if not records:
        print("No intermediate records found to build canonical dataset.")
        return

    headers = [
        'domain', 'role', 'skill_name', 'skill_category', 'required_level',
        'importance_weight', 'source', 'source_version', 'source_reference',
        'source_skill_id', 'source_occupation_id', 'source_occupation_title',
        'mapping_method', 'mapping_confidence', 'source_skill_name',
        'source_original_value', 'source_original_scale', 'source_relation_type'
    ]

    with open(output_csv, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
        writer.writeheader()
        for r in records:
            writer.writerow(r)
            
    print(f"Built canonical dataset with {len(records)} records at {output_csv}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    build_canonical(
        os.path.join(base_dir, 'data', 'benchmarks', 'intermediate_onet.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'intermediate_esco.json'),
        os.path.join(base_dir, 'data', 'benchmarks', 'role_skill_benchmarks.csv')
    )
