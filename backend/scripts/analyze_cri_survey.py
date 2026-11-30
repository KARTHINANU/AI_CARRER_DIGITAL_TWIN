import pandas as pd
import json
import os
from pathlib import Path

def analyze_survey():
    base_dir = Path(__file__).parent.parent
    excel_path = base_dir / 'data' / 'cri' / 'final_year_project responses.xlsx'
    report_path = base_dir / 'reports' / 'cri_weight_analysis.json'

    if not excel_path.exists():
        raise FileNotFoundError(f"Excel file not found at {excel_path}")

    # Read the excel file
    df = pd.read_excel(excel_path)
    df.dropna(how='all', inplace=True)

    # Columns
    col_T = 'How important is Technical Skill (T) in determining the overall career readiness of a final-year student?  '
    col_R = 'How important is Resume Quality (R) in determining the overall career readiness of a final-year student?  '
    col_C = 'How important is Coding (C) in determining the overall career readiness of a final-year student?  '
    col_I = 'How important is Interview/Communication (I) in determining the overall career readiness of a final-year student?  '
    col_P = 'How important is Projects/Certification (P) in determining the overall career readiness of a final-year student?  '
    col_val = "Do you think these five dimensions collectively provide a reasonable measure of a student's career readiness?  "
    col_role = 'What is your role? '

    df.dropna(subset=[col_role], inplace=True)

    required_cols = [col_T, col_R, col_C, col_I, col_P, col_val]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Required column '{col}' not found in Excel.")

    # Validate range
    for col in [col_T, col_R, col_C, col_I, col_P, col_val]:
        invalid = df[~df[col].between(1, 5, inclusive='both')]
        if not invalid.empty:
            print(f"Invalid values in {col}:")
            print(invalid[col].tolist())
            # We'll ignore the exception if it's just NaN or text
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Calculate statistics
    response_count = len(df)
    
    mean_T = float(df[col_T].mean())
    mean_R = float(df[col_R].mean())
    mean_C = float(df[col_C].mean())
    mean_I = float(df[col_I].mean())
    mean_P = float(df[col_P].mean())

    total_mean = mean_T + mean_R + mean_C + mean_I + mean_P

    weight_T = mean_T / total_mean
    weight_R = mean_R / total_mean
    weight_C = mean_C / total_mean
    weight_I = mean_I / total_mean
    weight_P = mean_P / total_mean

    weight_sum = weight_T + weight_R + weight_C + weight_I + weight_P

    val_mean = float(df[col_val].mean())
    val_positive_rate = float(len(df[df[col_val] >= 4]) / response_count)

    report = {
        "response_count": response_count,
        "means": {
            "T": mean_T,
            "R": mean_R,
            "C": mean_C,
            "I": mean_I,
            "P": mean_P
        },
        "weights": {
            "T": weight_T,
            "R": weight_R,
            "C": weight_C,
            "I": weight_I,
            "P": weight_P
        },
        "weight_sum": weight_sum,
        "validation_mean": val_mean,
        "validation_positive_rate": val_positive_rate,
        "source_file": "backend/data/cri/final_year_project responses.xlsx"
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4)
        
    print(f"Analysis complete. Generated report at {report_path}")
    print(f"Response count: {response_count}")
    print("Weights:", report["weights"])

if __name__ == '__main__':
    analyze_survey()
