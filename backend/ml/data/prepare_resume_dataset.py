import os
import pandas as pd
from pathlib import Path
import re

def prepare_data():
    base_dir = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'resume dataset')))
    csv_path = base_dir / 'Resume' / 'Resume.csv'
    
    if not csv_path.exists():
        print("Kaggle Resume.csv not found.")
        return
        
    df = pd.read_csv(csv_path)
    
    # Required columns check
    if 'Resume_str' not in df.columns or 'Category' not in df.columns or 'ID' not in df.columns:
        print("Required columns missing in dataset.")
        return
        
    # Drop missing text/targets
    df = df.dropna(subset=['Resume_str', 'Category'])
    
    # Text normalization
    def normalize_text(text):
        if pd.isna(text):
            return ""
        text = str(text)
        # normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
        
    df['resume_text'] = df['Resume_str'].apply(normalize_text)
    
    # Rename for standard schema
    processed_df = pd.DataFrame({
        'resume_id': df['ID'],
        'resume_text': df['resume_text'],
        'category': df['Category']
    })
    
    processed_dir = Path(__file__).parent / 'processed'
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = processed_dir / 'processed_resume_dataset.csv'
    processed_df.to_csv(output_path, index=False)
    print(f"Processed dataset saved to {output_path} with {len(processed_df)} records.")

if __name__ == "__main__":
    prepare_data()
