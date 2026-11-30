import os
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent.parent.parent / 'ml' / 'models' / 'resume_quality_model.joblib'

def predict_resume_quality(features: dict) -> dict:
    """
    Predicts resume quality based on extracted features.
    If the model doesn't exist (because we haven't got enough real labels yet),
    it correctly returns a 'model_not_available' state without inventing a fake score.
    """
    if not MODEL_PATH.exists():
        return {
            "status": "model_not_available",
            "reason": "Sufficient human evaluation labels have not yet been collected to train a trusted regression model."
        }
        
    try:
        model = joblib.load(MODEL_PATH)
        # Note: Depending on the pipeline, we would format the `features` 
        # into the expected array/DataFrame structure before calling predict()
        # placeholder for the actual predict logic once a model is trained:
        # score = model.predict([formatted_features])[0]
        # return {"status": "success", "score": float(score)}
        return {"status": "model_not_available", "reason": "Implementation pending model schema"}
    except Exception as e:
        return {
            "status": "error",
            "reason": f"Failed to load or predict with model: {str(e)}"
        }
