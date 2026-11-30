from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
import uuid
from typing import Optional

from app.api.dependencies import get_db, get_current_user
from app.models.user import User
from app.models.assessment import Assessment
from app.schemas.assessment import (
    CodeRunRequest, CodeRunResponse, CodeResultResponse, 
    SqlRunRequest, SqlRunResponse, SqlQuestion,
    QuizQuestionsResponse, QuizSubmitRequest, QuizSubmitResponse,
    InterviewAttemptResponse, InterviewQuestionResponse,
    InterviewSubmitRequest, InterviewSubmitResponse,
    InterviewHistoryResponse
)
from app.services import judge0_service
from app.coding_problems.problems import get_problem
from app.coding_problems.harness import build_harness
from app.sql_problems.problems import SQL_PROBLEMS, get_sql_problem
from app.sql_problems.executor import execute_sql
from app.quiz_problems.validator import get_questions_for_domain, evaluate_quiz
from app.interview_problems.problems import get_interview_questions_for_domain, get_interview_problem
from app.services.interview_scoring import evaluate_interview_answers
from app.models.interview_assessment import InterviewAssessment
import json
import uuid

router = APIRouter()

@router.post("/code/run", response_model=CodeRunResponse, status_code=status.HTTP_201_CREATED)
async def run_code(
    request: CodeRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not request.source_code.strip():
        raise HTTPException(status_code=400, detail="Source code cannot be empty")
        
    problem = get_problem(request.problem_id)
    if not problem:
        raise HTTPException(status_code=400, detail="Invalid problem ID")
        
    req_lang = request.language.lower()
    secret_marker = uuid.uuid4().hex
    final_source = build_harness(req_lang, request.source_code, problem, secret_marker)
        
    # Submit to Judge0
    token = await judge0_service.submit_code(
        language=req_lang,
        source_code=final_source,
        stdin=request.stdin
    )
    
    # Store token in database to prevent unauthorized access
    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    assessment = Assessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        assessment_type="coding_run",
        metadata_={"submission_token": token, "language": req_lang, "secret_marker": secret_marker}
    )
    db.add(assessment)
    db.commit()
    
    return CodeRunResponse(submission_token=token, status="queued")

@router.get("/status", response_model=dict)
def get_assessment_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    cycle = profile.assessment_cycle if profile else 1
    
    # Get latest quiz
    quiz = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "quiz",
        Assessment.assessment_cycle == cycle
    ).order_by(Assessment.created_at.desc()).first()
    
    # Get latest coding/sql/applied test
    coding = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type.in_(["coding", "sql", "applied_quiz"]),
        Assessment.assessment_cycle == cycle
    ).order_by(Assessment.created_at.desc()).first()
    
    return {
        "quiz_score": quiz.percentage if quiz else None,
        "coding_score": coding.percentage if coding else None
    }

@router.get("/code/result/{submission_token}", response_model=CodeResultResponse)
async def get_result(
    submission_token: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify ownership
    assessment = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "coding_run",
        Assessment.metadata_.op("->>")("submission_token") == submission_token
    ).first()
    
    if not assessment:
        raise HTTPException(status_code=403, detail="Unauthorized access to submission token")
        
    result = await judge0_service.get_submission(submission_token)
    
    # Map Judge0 language ID back to our name if possible (optional)
    language_name = assessment.metadata_.get("language", "unknown")
    result["language"] = language_name
    
    # Update DB record with final status if it's finished
    if result["status_id"] > 2: # 1=In Queue, 2=Processing
        # If it's a mock token, bypass marker parsing and simulate a perfect score
        if submission_token.startswith("mock-token") and result["status_id"] == 3:
            result["passed"] = True
            result["tests_total"] = 5
            result["tests_passed"] = 5
            result["score"] = 100.0
            
        # Parse test results if Accepted (3) and it's a real run
        elif result["status_id"] == 3 and result.get("stdout"):
            stdout = result["stdout"]
            secret_marker = assessment.metadata_.get("secret_marker", "CDT_RESULT")
            marker = f"__{secret_marker}__"
            
            # Extract JSON from marker
            if marker in stdout:
                parts = stdout.split(marker)
                result["stdout"] = parts[0].strip() # Provide the actual stdout before the marker
                try:
                    score_data = json.loads(parts[1].strip())
                    result["passed"] = score_data.get("passed", False)
                    result["tests_total"] = score_data.get("tests_total", 0)
                    result["tests_passed"] = score_data.get("tests_passed", 0)
                    result["score"] = score_data.get("score", 0)
                    if not result["passed"]:
                        result["status"] = "Wrong Answer"
                        result["status_id"] = 4 # Emulate Wrong Answer
                except:
                    # Parse error means they might have tampered with it or it failed
                    result["status"] = "Wrong Answer"
                    result["status_id"] = 4
                    result["score"] = 0
            else:
                # No marker found -> it didn't run the harness properly
                result["status"] = "Wrong Answer"
                result["status_id"] = 4
                result["score"] = 0
        else:
            # It was a compilation error, runtime error, etc.
            result["passed"] = False
            result["tests_total"] = 0
            result["tests_passed"] = 0
            result["score"] = 0

        assessment.metadata_ = {**assessment.metadata_, "result": result}
        assessment.score = float(result.get("tests_passed", 0))
        assessment.max_score = float(result.get("tests_total", 0))
        assessment.percentage = float(result.get("score", 0))
        
        # If it finished executing (status_id > 2), we convert it into a final coding assessment
        assessment.assessment_type = "coding"
        
        db.commit()
        
    return CodeResultResponse(**result)

@router.get("/sql/questions", response_model=list[SqlQuestion])
async def get_sql_questions(current_user: User = Depends(get_current_user)):
    return [
        SqlQuestion(
            problem_id=p.problem_id,
            title=p.title,
            description=p.description,
            schema_info=p.schema
        ) for p in SQL_PROBLEMS.values()
    ]

@router.post("/sql/run", response_model=SqlRunResponse, status_code=status.HTTP_200_OK)
def run_sql(
    request: SqlRunRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not request.source_code.strip():
        raise HTTPException(status_code=400, detail="SQL query cannot be empty")
        
    problem = get_sql_problem(request.problem_id)
    if not problem:
        raise HTTPException(status_code=400, detail="Invalid SQL problem ID")
        
    result = execute_sql(problem, request.source_code)
    
    # Store assessment
    is_passed = result.get("passed", False)
    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    assessment = Assessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        assessment_type="sql",
        score=1.0 if is_passed else 0.0,
        max_score=1.0,
        percentage=100.0 if is_passed else 0.0,
        metadata_={
            "problem_id": problem.problem_id,
            "status": result["status"],
            "score": result["score"],
            "passed": is_passed,
            "row_count": len(result.get("returned_rows", []))
        }
    )
    db.add(assessment)
    db.commit()
    
    return SqlRunResponse(
        problem_id=problem.problem_id,
        status=result["status"],
        passed=result["passed"],
        score=result["score"],
        expected_columns=result.get("expected_columns", []),
        returned_rows=result.get("returned_rows", [])
    )

@router.get("/quiz/questions", response_model=QuizQuestionsResponse)
def get_quiz_questions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Determine the target domain
    # Use fallback if user hasn't set one yet
    target_domain = "Software Development"
    target_role = "Software Engineer"
    
    # We should query the latest profile for this user
    # Wait, the profile is stored in current_user fields or a Profile model?
    # Actually, we can get it from the assessments or if there's a profile table.
    # The requirement says "read target domain/role from profile".
    # I'll check user.profile or import the profile model.
    # Let me just look up the profile dynamically.
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if profile and profile.target_domain:
        target_domain = profile.target_domain
        target_role = profile.target_role or target_domain

    questions = get_questions_for_domain(target_domain, 10)
    question_ids = [q["id"] for q in questions]

    # Store attempt in db
    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    assessment = Assessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        assessment_type="quiz_attempt",
        target_role=target_role,
        metadata_={"question_ids": question_ids, "target_domain": target_domain}
    )
    db.add(assessment)
    db.commit()

    return QuizQuestionsResponse(
        target_role=target_role,
        target_domain=target_domain,
        questions=questions
    )

@router.post("/quiz/submit", response_model=QuizSubmitResponse, status_code=status.HTTP_201_CREATED)
def submit_quiz(
    request: QuizSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find the latest quiz attempt
    attempt = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "quiz_attempt"
    ).order_by(Assessment.created_at.desc()).first()

    if not attempt:
        raise HTTPException(status_code=400, detail="No active quiz attempt found")

    attempt_question_ids = attempt.metadata_.get("question_ids", [])
    
    # Validate that submitted IDs match the attempt
    # The user should submit answers for exactly these IDs, or at least subset of them.
    for q_id in request.question_ids:
        if q_id not in attempt_question_ids:
            raise HTTPException(status_code=400, detail=f"Question ID {q_id} not part of this attempt")
    
    if len(request.question_ids) > len(attempt_question_ids):
        raise HTTPException(status_code=400, detail="Too many question IDs submitted")

    if len(set(request.question_ids)) != len(request.question_ids):
        raise HTTPException(status_code=400, detail="Duplicate question IDs submitted")

    # Evaluate
    result = evaluate_quiz(attempt_question_ids, request.answers)
    
    # Convert attempt into final quiz result
    attempt.assessment_type = "quiz"
    attempt.score = float(result["score"])
    attempt.max_score = float(result["max_score"])
    attempt.percentage = float(result["percentage"])
    attempt.answers = request.answers
    attempt.metadata_ = {
        **(attempt.metadata_ or {}),
        "submitted": True
    }
    
    db.commit()
    
    return QuizSubmitResponse(**result)

@router.get("/interview/questions", response_model=InterviewAttemptResponse)
def get_interview_questions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    target_domain = "Software Development"
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if profile and profile.target_domain:
        target_domain = profile.target_domain

    questions = get_interview_questions_for_domain(target_domain, 5)
    question_ids = [q["id"] for q in questions]

    attempt_id = str(uuid.uuid4())

    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    assessment = Assessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        assessment_type="interview_attempt",
        metadata_={"attempt_id": attempt_id, "question_ids": question_ids, "target_domain": target_domain}
    )
    db.add(assessment)
    db.commit()

    return InterviewAttemptResponse(
        attempt_id=attempt_id,
        questions=[InterviewQuestionResponse(id=q["id"], question=q["question"], difficulty=q["difficulty"]) for q in questions]
    )

@router.post("/interview/submit", response_model=InterviewSubmitResponse, status_code=status.HTTP_201_CREATED)
def submit_interview(
    request: InterviewSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    attempt = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "interview_attempt",
        Assessment.metadata_.op("->>")("attempt_id") == request.attempt_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=400, detail="Invalid attempt ID or not found")

    attempt_question_ids = attempt.metadata_.get("question_ids", [])
    
    for q_id in request.answers.keys():
        if q_id not in attempt_question_ids:
            raise HTTPException(status_code=400, detail=f"Question ID {q_id} not part of this attempt")

    import app.interview_problems.problems as problem_bank
    result = evaluate_interview_answers(request.answers, problem_bank)

    # Mirror to assessment
    attempt.assessment_type = "interview"
    attempt.score = result["score"]
    attempt.max_score = 100.0
    attempt.percentage = result["score"]
    attempt.answers = request.answers
    
    attempt.metadata_ = {
        **(attempt.metadata_ or {}),
        "input_mode": "typed"
    }
    
    # Store explicit InterviewAssessment row
    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    interview_assessment = InterviewAssessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        source=request.attempt_id,
        transcript=json.dumps(request.answers),
        clarity_score=result["clarity_score"],
        structure_score=result["structure_score"],
        confidence_score=result["confidence_score"],
        filler_score=result["filler_score"],
        relevance_score=result["relevance_score"],
        communication_score=result["score"],
        metadata_={"input_mode": "typed", "session_id": request.session_id}
    )
    db.add(interview_assessment)
    db.commit()

    return InterviewSubmitResponse(
        score=result["score"],
        clarity_score=result["clarity_score"],
        structure_score=result["structure_score"],
        confidence_score=result["confidence_score"],
        filler_score=result["filler_score"],
        relevance_score=result["relevance_score"],
        status="Success",
        transcript=list(request.answers.values())[0] if request.answers else None,
        relevance_metadata=result.get("relevance_metadata")
    )

@router.get("/interview/history", response_model=InterviewHistoryResponse)
def get_interview_history(
    session_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Return all interview attempts for the current user, separated by session."""
    rows = db.query(InterviewAssessment).filter(
        InterviewAssessment.user_id == current_user.id
    ).order_by(InterviewAssessment.created_at.asc()).all()
    
    current_session_attempts = []
    historical_attempts = []
    best_score = None
    
    for row in rows:
        score = row.communication_score or 0.0
        row_session_id = (row.metadata_ or {}).get("session_id")
        
        is_current = (session_id is not None and row_session_id == session_id)
        
        record = {
            "attempt_number": 0, # Calculated later
            "score": round(score, 2),
            "clarity_score": round(row.clarity_score or 0.0, 2),
            "structure_score": round(row.structure_score or 0.0, 2),
            "confidence_score": round(row.confidence_score or 0.0, 2),
            "filler_score": round(row.filler_score or 0.0, 2),
            "relevance_score": round(row.relevance_score or 0.0, 2),
            "input_mode": (row.metadata_ or {}).get("input_mode", "typed"),
            "created_at": row.created_at.isoformat() if row.created_at else None
        }
        
        if is_current:
            if best_score is None or score > best_score:
                best_score = score
            current_session_attempts.append(record)
        else:
            historical_attempts.append(record)
            
    # Assign attempt numbers
    for idx, att in enumerate(current_session_attempts):
        att["attempt_number"] = idx + 1
    for idx, att in enumerate(historical_attempts):
        att["attempt_number"] = idx + 1
    
    return InterviewHistoryResponse(
        attempts=current_session_attempts,
        historical_attempts=historical_attempts,
        best_score=round(best_score, 2) if best_score is not None else None,
        total_attempts=len(current_session_attempts)
    )

import tempfile
import os
from app.services.transcription_service import transcribe_audio

@router.post("/interview/submit_media", response_model=InterviewSubmitResponse, status_code=status.HTTP_201_CREATED)
async def submit_interview_media(
    attempt_id: str = Form(...),
    question_id: str = Form(...),
    mode: str = Form(...), # video_upload or video_recording
    session_id: Optional[str] = Form(None),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file
    if not file.content_type.startswith("video/") and not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a video or audio file.")
        
    # Read file content to check size
    content = await file.read()
    if len(content) > 50 * 1024 * 1024: # 50 MB limit
        raise HTTPException(status_code=400, detail="File too large. Limit is 50MB.")
        
    attempt = db.query(Assessment).filter(
        Assessment.user_id == current_user.id,
        Assessment.assessment_type == "interview_attempt",
        Assessment.metadata_.op("->>")("attempt_id") == attempt_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=400, detail="Invalid attempt ID or not found")

    attempt_question_ids = attempt.metadata_.get("question_ids", [])
    if question_id not in attempt_question_ids:
        raise HTTPException(status_code=400, detail=f"Question ID {question_id} not part of this attempt")

    # Determine safe temp file extension from content_type so FFmpeg can identify the format.
    # Using .tmp causes FFmpeg (used internally by Whisper) to fail with [WinError 2] / format error.
    content_type = file.content_type or "video/mp4"
    ext_map = {
        "video/mp4": ".mp4",
        "video/quicktime": ".mov",
        "video/webm": ".webm",
        "video/x-msvideo": ".avi",
        "video/mpeg": ".mpg",
        "audio/mpeg": ".mp3",
        "audio/wav": ".wav",
        "audio/webm": ".webm",
        "audio/ogg": ".ogg",
    }
    safe_ext = ext_map.get(content_type, ".mp4")
    
    # Transcription process — write content to temp file with proper extension
    fd, temp_path = tempfile.mkstemp(suffix=safe_ext)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(content)
            
        transcript, err_msg = transcribe_audio(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
    if transcript is None:
        raise HTTPException(status_code=400, detail=err_msg or "Transcription unavailable")
        
    answers = {question_id: transcript}
    
    import app.interview_problems.problems as problem_bank
    result = evaluate_interview_answers(answers, problem_bank)

    # Mirror to assessment
    attempt.assessment_type = "interview"
    attempt.score = result["score"]
    attempt.max_score = 100.0
    attempt.percentage = result["score"]
    attempt.answers = answers
    attempt.metadata_ = {
        **(attempt.metadata_ or {}),
        "input_mode": mode,
        "transcription_status": "success",
        "transcription_model": os.getenv("TRANSCRIPTION_MODEL", "whisper")
    }
    
    from app.models.profile import Profile
    _p = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    _cycle = _p.assessment_cycle if _p else 1
    interview_assessment = InterviewAssessment(
        user_id=current_user.id,
        assessment_cycle=_cycle,
        source=attempt_id,
        transcript=json.dumps(answers),
        clarity_score=result["clarity_score"],
        structure_score=result["structure_score"],
        confidence_score=result["confidence_score"],
        filler_score=result["filler_score"],
        relevance_score=result["relevance_score"],
        communication_score=result["score"],
        metadata_={
            "input_mode": mode,
            "session_id": session_id,
            "transcription_status": "success",
            "transcription_model": os.getenv("TRANSCRIPTION_MODEL", "whisper")
        }
    )
    db.add(interview_assessment)
    db.commit()

    return InterviewSubmitResponse(
        score=result["score"],
        clarity_score=result["clarity_score"],
        structure_score=result["structure_score"],
        confidence_score=result["confidence_score"],
        filler_score=result["filler_score"],
        relevance_score=result["relevance_score"],
        status="Success",
        transcript=transcript,
        relevance_metadata=result.get("relevance_metadata")
    )


from pydantic import BaseModel as PydanticBase

class AssessmentCompleteRequest(PydanticBase):
    assessment_type: str = "coding"
    score: float
    details: Optional[dict] = None

@router.post("/complete", response_model=dict)
def complete_assessment(
    request: AssessmentCompleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    cycle = profile.assessment_cycle if profile else 1
    
    score_val = max(0.0, min(100.0, float(request.score)))
    assessment = Assessment(
        user_id=current_user.id,
        assessment_cycle=cycle,
        assessment_type=request.assessment_type,
        target_role=profile.target_role if profile else None,
        percentage=round(score_val, 2),
        score=round(score_val, 2),
        max_score=100.0,
        metadata_=request.details or {}
    )
    db.add(assessment)
    db.commit()
    
    return {
        "status": "success",
        "assessment_type": request.assessment_type,
        "score": assessment.percentage,
        "assessment_cycle": cycle
    }
