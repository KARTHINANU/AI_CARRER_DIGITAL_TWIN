import os
import json
import pandas as pd
import joblib
from datetime import datetime, timezone
import platform
import sklearn
import numpy as np
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix

def train_category_model():
    processed_csv = Path(__file__).parent.parent / 'data' / 'processed' / 'processed_resume_dataset.csv'
    if not processed_csv.exists():
        print("Processed dataset not found. Run prepare_resume_dataset.py first.")
        return
        
    df = pd.read_csv(processed_csv)
    df = df.dropna(subset=['resume_text', 'category'])
    
    X = df['resume_text']
    y = df['category']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
        ('clf', LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42))
    ])
    
    print("Training category classification model...")
    pipeline.fit(X_train, y_train)
    
    print("Evaluating model...")
    y_pred = pipeline.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    macro_p = precision_score(y_test, y_pred, average='macro', zero_division=0)
    macro_r = recall_score(y_test, y_pred, average='macro', zero_division=0)
    macro_f1 = f1_score(y_test, y_pred, average='macro', zero_division=0)
    weighted_f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    
    metrics = {
        "accuracy": acc,
        "macro_precision": macro_p,
        "macro_recall": macro_r,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1
    }
    
    reports_dir = Path(__file__).parent.parent / 'reports'
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    with open(reports_dir / 'category_classification_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)
        
    with open(reports_dir / 'category_classification_report.txt', 'w') as f:
        f.write("Classification Report\n=====================\n")
        f.write(classification_report(y_test, y_pred, zero_division=0))
        f.write("\n\nConfusion Matrix\n================\n")
        f.write(np.array2string(confusion_matrix(y_test, y_pred)))
        
    models_dir = Path(__file__).parent.parent / 'models'
    models_dir.mkdir(parents=True, exist_ok=True)
    model_path = models_dir / 'resume_category_model.joblib'
    
    joblib.dump(pipeline, model_path)
    
    metadata = {
        "model_type": "Pipeline(TfidfVectorizer, LogisticRegression)",
        "dataset_name": "Kaggle Resume Dataset",
        "dataset_row_count": len(df),
        "target_column": "category",
        "train_size": len(X_train),
        "test_size": len(X_test),
        "random_state": 42,
        "python_version": platform.python_version(),
        "pandas_version": pd.__version__,
        "numpy_version": np.__version__,
        "sklearn_version": sklearn.__version__,
        "joblib_version": joblib.__version__,
        "training_timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": metrics
    }
    
    with open(models_dir / 'model_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
        
    print(f"Model saved to {model_path}")
    print(f"Accuracy: {acc:.4f}, Macro F1: {macro_f1:.4f}")

if __name__ == "__main__":
    train_category_model()
