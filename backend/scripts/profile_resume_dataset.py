import os
import json
import pandas as pd
from pathlib import Path

def profile_dataset():
    base_dir = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'resume dataset')))
    csv_path = base_dir / 'Resume' / 'Resume.csv'
    pdf_base_dir = base_dir / 'data' / 'data'
    
    report = {
        "dataset_path": str(base_dir),
        "csv_exists": False,
        "pdf_base_exists": False,
    }
    
    if csv_path.exists():
        report["csv_exists"] = True
        df = pd.read_csv(csv_path)
        report["row_count"] = int(len(df))
        report["column_count"] = int(len(df.columns))
        report["columns"] = list(df.columns)
        
        # null summary
        report["null_summary"] = df.isnull().sum().to_dict()
        report["duplicate_count"] = int(df.duplicated().sum())
        
        # ID check
        if 'ID' in df.columns:
            report["id_unique_count"] = int(df['ID'].nunique())
            
        # Category check
        category_col = None
        for col in ['Category', 'category', 'Category_str']:
            if col in df.columns:
                category_col = col
                break
                
        if category_col:
            report["category_column"] = category_col
            report["category_distribution"] = df[category_col].value_counts().to_dict()
            report["category_count"] = len(report["category_distribution"])
            
        # Resume_str check
        if 'Resume_str' in df.columns:
            empty_count = int(df['Resume_str'].isnull().sum() + (df['Resume_str'] == '').sum())
            str_lengths = df['Resume_str'].dropna().apply(len)
            report["resume_str_stats"] = {
                "missing_or_empty": empty_count,
                "min_length": int(str_lengths.min()) if not str_lengths.empty else 0,
                "max_length": int(str_lengths.max()) if not str_lengths.empty else 0,
                "avg_length": float(str_lengths.mean()) if not str_lengths.empty else 0,
            }
            
        if 'Resume_html' in df.columns:
            report["resume_html_populated"] = int(df['Resume_html'].notnull().sum())
            
    if pdf_base_dir.exists():
        report["pdf_base_exists"] = True
        pdf_count = 0
        categories = []
        for cat_dir in pdf_base_dir.iterdir():
            if cat_dir.is_dir():
                categories.append(cat_dir.name)
                for file in cat_dir.glob("*.pdf"):
                    pdf_count += 1
        
        report["pdf_directory_count"] = len(categories)
        report["total_pdf_count"] = pdf_count
        
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    report_file = reports_dir / "resume_dataset_profile.json"
    
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)
        
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    profile_dataset()
