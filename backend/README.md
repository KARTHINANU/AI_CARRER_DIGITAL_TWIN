# AI Career Digital Twin - Backend

## Purpose
Backend foundation for personalized career readiness assessment.

## Setup Instructions

### 1. Create Virtual Environment

**Windows:**
```shell
python -m venv .venv
```

### 2. Activate Virtual Environment

**PowerShell:**
```shell
.venv\Scripts\Activate.ps1
```
**CMD:**
```shell
.venv\Scripts\activate
```

### 3. Install Dependencies
```shell
pip install -r requirements.txt
```

### 4. Run the Development Server
```shell
uvicorn app.main:app --reload
```

## API Documentation

- **Health Endpoint:** `GET /api/v1/health`
- **Swagger UI:** `/docs`
- **ReDoc:** `/redoc`

## Future Modules
This backend will eventually include:
- Authentication
- Student Profile
- Resume Intelligence & Text Extraction
- ML Resume Scoring
- Assessments (Role-dependent technical assessments)
- Interview Analysis
- Dynamic CRI (Career Readiness Index) Calculation
- Recommendations & Career Roadmap
- CRI History
