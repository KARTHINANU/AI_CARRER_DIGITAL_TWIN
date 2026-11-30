from pydantic import BaseModel, Field
from typing import Optional

class CodeRunRequest(BaseModel):
    problem_id: str = Field(..., description="The ID of the coding problem")
    language: str = Field(..., description="Programming language identifier (e.g., python, java)")
    source_code: str = Field(..., max_length=10000, description="Source code to execute")
    stdin: Optional[str] = Field(None, max_length=5000, description="Standard input for the program")

class CodeRunResponse(BaseModel):
    submission_token: str
    status: str

class CodeResultResponse(BaseModel):
    submission_token: str
    status_id: int
    status: str
    passed: bool = False
    tests_total: int = 0
    tests_passed: int = 0
    score: int = 0
    stdout: Optional[str]
    stderr: Optional[str]
    compile_output: Optional[str]
    time: Optional[str]
    memory: Optional[int]
    language: str

class SqlQuestion(BaseModel):
    problem_id: str
    title: str
    description: str
    schema_info: str

class SqlRunRequest(BaseModel):
    problem_id: str = Field(..., description="The ID of the SQL problem")
    source_code: str = Field(..., max_length=10000, description="SQL query to execute")

class SqlRunResponse(BaseModel):
    problem_id: str
    status: str
    passed: bool
    score: int
    expected_columns: list = []
    returned_rows: list = []

class QuizQuestion(BaseModel):
    id: str
    question: str
    options: list[str]
    difficulty: str

class QuizQuestionsResponse(BaseModel):
    assessment_type: str = "quiz"
    target_role: str
    target_domain: str
    questions: list[QuizQuestion]

class QuizSubmitRequest(BaseModel):
    question_ids: list[str] = Field(..., min_length=1)
    answers: dict[str, str]

class QuizSubmitResponse(BaseModel):
    score: int
    max_score: int
    percentage: float
    results: dict[str, dict] = {}

class InterviewQuestionResponse(BaseModel):
    id: str
    question: str
    difficulty: str

class InterviewAttemptResponse(BaseModel):
    attempt_id: str
    questions: list[InterviewQuestionResponse]

class InterviewSubmitRequest(BaseModel):
    attempt_id: str
    session_id: Optional[str] = None
    answers: dict[str, str]

class InterviewSubmitResponse(BaseModel):
    score: float
    clarity_score: float
    structure_score: float
    confidence_score: float
    filler_score: float
    relevance_score: float
    status: str
    transcript: Optional[str] = None
    relevance_metadata: Optional[dict] = None

class InterviewAttemptRecord(BaseModel):
    attempt_number: int
    score: float
    clarity_score: float
    structure_score: float
    confidence_score: float
    filler_score: float
    relevance_score: float
    input_mode: str
    created_at: Optional[str] = None

class InterviewHistoryResponse(BaseModel):
    attempts: list[InterviewAttemptRecord]
    historical_attempts: list[InterviewAttemptRecord] = []
    best_score: Optional[float] = None
    total_attempts: int
