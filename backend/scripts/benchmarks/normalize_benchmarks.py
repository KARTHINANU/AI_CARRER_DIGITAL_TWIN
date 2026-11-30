"""
Skill Normalization Methodology

Our application uses:
required_level ∈ [0,5]
importance_weight ∈ [0,1]

O*NET 31.0:
- O*NET uses a Data Value scale from 1.0 to 7.0 for the "Level" (Scale ID 'LV') of a skill.
- O*NET uses a Data Value scale from 1.0 to 5.0 for the "Importance" (Scale ID 'IM') of a skill.

O*NET Normalization logic:
- Level (LV): 
  normalized_level = max(0.0, min(5.0, (onet_level - 1.0) / 6.0 * 5.0))
- Importance (IM):
  normalized_importance = max(0.0, min(1.0, (onet_importance - 1.0) / 4.0))

ESCO v1.2.1:
- ESCO does not provide a continuous numerical proficiency scale.
- It categorizes relationship status as "essential" or "optional" (in relationType column).
- Since ESCO provides categorical relationships rather than numeric proficiency, we preserve the categorical source evidence.
- We map essential to required_level = 3.5, importance_weight = 0.8
- We map optional to required_level = 2.0, importance_weight = 0.3
- (This numeric mapping is for backend parity, but the original source relation is preserved).
"""

def normalize_onet_level(onet_level: float) -> float:
    """Normalizes O*NET level (1-7) to (0-5)."""
    val = (onet_level - 1.0) / 6.0 * 5.0
    return max(0.0, min(5.0, round(val, 2)))

def normalize_onet_importance(onet_importance: float) -> float:
    """Normalizes O*NET importance (1-5) to (0-1)."""
    val = (onet_importance - 1.0) / 4.0
    return max(0.0, min(1.0, round(val, 2)))

def normalize_esco_skill(relation_type: str) -> tuple[float | None, float | None]:
    """Returns (required_level, importance_weight) as None, preserving categorical relation."""
    return None, None
