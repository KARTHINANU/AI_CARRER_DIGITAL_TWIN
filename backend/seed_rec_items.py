from app.db.database import SessionLocal
from app.models.profile import Profile
from app.services.recommendation_ml_service import RecommendationMLService
from app.api.routes.recommendations import get_recommendations
from app.models.user import User

db = SessionLocal()
try:
    profiles = db.query(Profile).filter(Profile.target_domain.isnot(None)).all()
    print(f"Generating recommendations for {len(profiles)} user profiles...")
    for p in profiles[:5]:
        user = db.query(User).filter(User.id == p.user_id).first()
        if user:
            try:
                get_recommendations(top_k=3, db=db, current_user=user)
                print(f"Generated for user {user.email}")
            except Exception as e:
                print(f"Skipped {user.email}: {e}")
finally:
    db.close()
