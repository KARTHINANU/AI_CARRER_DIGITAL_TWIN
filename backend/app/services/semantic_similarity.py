import logging

logger = logging.getLogger(__name__)

_model = None

def _get_model():
    global _model
    if _model is not None:
        return _model
        
    try:
        from sentence_transformers import SentenceTransformer
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        # CPU compatible, lightweight, deterministic
        # Cache in memory
        _model = SentenceTransformer('all-MiniLM-L6-v2', device=device)
        return _model
    except ImportError:
        logger.warning("sentence_transformers not installed. Semantic similarity unavailable.")
        return None
    except Exception as e:
        logger.error(f"Failed to load semantic similarity model: {e}")
        return None

def compute_similarity(text1: str, text2: str) -> float:
    """
    Computes cosine similarity between two texts.
    Returns a float between 0.0 and 100.0.
    Returns 0.0 if the model is unavailable.
    """
    if not text1.strip() or not text2.strip():
        return 0.0
        
    model = _get_model()
    if model is None:
        return 0.0
        
    try:
        from sentence_transformers import util
        embeddings1 = model.encode(text1, convert_to_tensor=True)
        embeddings2 = model.encode(text2, convert_to_tensor=True)
        
        # Compute cosine-similarities
        cosine_scores = util.cos_sim(embeddings1, embeddings2)
        score = cosine_scores.item()
        
        # Normalize to 0-100 and clip negative values to 0
        return max(0.0, min(100.0, score * 100.0))
    except Exception as e:
        logger.error(f"Error computing semantic similarity: {e}")
        return 0.0
