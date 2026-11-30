from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import health, auth, profile, resume, resume_evaluation, assessments, cri, role_benchmarks, skill_gaps, recommendations
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Backend foundation for personalized career readiness assessment.",
    docs_url="/docs",
    redoc_url="/redoc"
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "null",  # Allow local file:// execution for main.html frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(profile.router, prefix="/api/v1/profile", tags=["Profile"])
app.include_router(resume.router, prefix="/api/v1/resumes", tags=["Resume"])
app.include_router(resume_evaluation.router, prefix="/api/v1/resumes", tags=["Evaluation"])
app.include_router(assessments.router, prefix="/api/v1/assessments", tags=["Assessments"])
app.include_router(cri.router, prefix="/api/v1/cri", tags=["CRI"])
app.include_router(role_benchmarks.router, prefix="/api/v1", tags=["Benchmarks"])
app.include_router(skill_gaps.router, prefix="/api/v1/skill-gaps", tags=["Skill Gaps"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["Recommendations"])

@app.get("/")
def read_root():
    return {"message": f"Welcome to {settings.app_name} API"}
