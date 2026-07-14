"""
API Models - Pydantic Schemas for Request/Response Validation
All models used by the API endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============================================
# STUDENT MODELS
# ============================================

class StudentCreate(BaseModel):
    """Create a new student"""
    student_name: str = Field(..., description="Full name of student")
    register_number: str = Field(..., description="Unique register number")
    subject: str = Field(..., description="Subject name")


class StudentResponse(BaseModel):
    """Student information response"""
    id: int
    student_name: str
    register_number: str
    subject: str
    
    class Config:
        from_attributes = True


class StudentListResponse(BaseModel):
    """List of all students"""
    students: List[StudentResponse]
    total: int


# ============================================
# EVALUATION MODELS
# ============================================

class MarkRequest(BaseModel):
    """Request to save/update marks"""
    register_number: str = Field(..., description="Student register number")
    question_no: str = Field(..., description="Question number (e.g., A1, B2, C3)")
    section: str = Field(..., description="Section (A, B, C)")
    marks: int = Field(..., ge=0, description="Marks awarded (0-10)")


class MarkResponse(BaseModel):
    """Marks response"""
    register_number: str
    question_no: str
    section: str
    marks: int


class EvaluationStatusResponse(BaseModel):
    """Current evaluation status"""
    register_number: str
    student_name: str
    subject: str
    current_question: Optional[int] = None
    current_question_no: Optional[str] = None
    total_marks: int = 0
    total_questions: int = 0
    answered_questions: int = 0
    percentage_complete: float = 0.0
    is_finished: bool = False
    section_breakdown: Optional[Dict[str, Any]] = None


class EvaluationSummaryResponse(BaseModel):
    """Full evaluation summary with all marks"""
    register_number: str
    student_name: str
    subject: str
    questions: List[Dict[str, Any]]
    total_marks: int
    max_marks: int
    section_breakdown: Dict[str, Any]
    is_finished: bool


# ============================================
# QUESTION MODELS
# ============================================

class QuestionResponse(BaseModel):
    """Single question with student answer"""
    index: int
    question_no: str
    section: str
    question: str
    answer: str
    marks: Optional[int] = None
    max_marks: int = 10


class QuestionListResponse(BaseModel):
    """List of all questions"""
    questions: List[QuestionResponse]
    total: int
    current_index: int


# ============================================
# ANSWER KEY MODELS
# ============================================

class AnswerKeyResponse(BaseModel):
    """Answer key for a subject"""
    subject: str
    answer_key: Dict[str, str]
    total_questions: int


class CheckAnswerRequest(BaseModel):
    """Request to check a student answer"""
    register_number: str = Field(..., description="Student register number")
    question_no: str = Field(..., description="Question to check")
    student_answer: Optional[str] = None  # If not provided, get from session


class CheckAnswerResponse(BaseModel):
    """Response from checking an answer"""
    question_no: str
    student_answer: str
    expected_answer: str
    similarity: float
    fuzzy_score: float
    keyword_score: float
    matched_keywords: List[str]
    missing_keywords: List[str]
    suggestion: str
    suggested_marks: int
    max_marks: int
    section: str
    skipped: bool
    is_longer: bool
    student_word_count: int
    expected_word_count: int


# ============================================
# RESULT MODELS
# ============================================

class ResultResponse(BaseModel):
    """Final result for a student"""
    register_number: str
    student_name: str
    subject: str
    total_marks: int
    max_marks: int
    percentage: float
    grade: str
    grade_description: str
    section_a_total: int
    section_a_max: int
    section_b_total: int
    section_b_max: int
    section_c_total: int
    section_c_max: int
    section_a_best_used: List[int]
    section_b_best_used: List[int]
    section_c_best_used: List[int]
    evaluated_at: Optional[str] = None


class ResultListResponse(BaseModel):
    """List of all results"""
    results: List[ResultResponse]
    total: int


# ============================================
# REVALUATION MODELS
# ============================================

class RevaluationRequest(BaseModel):
    """Request to revaluate a question"""
    register_number: str = Field(..., description="Student register number")
    question_no: str = Field(..., description="Question to revaluate")
    new_marks: int = Field(..., ge=0, description="New marks to assign")
    reason: Optional[str] = Field(None, description="Reason for revaluation")


class RevaluationResponse(BaseModel):
    """Revaluation result"""
    register_number: str
    question_no: str
    old_marks: int
    new_marks: int
    reason: Optional[str]
    similarity: Optional[int]
    timestamp: str


class RevaluationHistoryResponse(BaseModel):
    """Revaluation history for a student"""
    register_number: str
    history: List[RevaluationResponse]
    total_changes: int


# ============================================
# SESSION MODELS
# ============================================

class SessionResponse(BaseModel):
    """Current session state"""
    register_number: str
    current_question: int
    total_marks: int
    is_active: bool
    file_loaded: bool
    student_name: str
    subject: str


class SessionSaveRequest(BaseModel):
    """Save session state"""
    register_number: str = Field(..., description="Student register number")
    current_question: int = Field(..., description="Current question index")
    total_marks: int = Field(..., description="Total marks so far")


# ============================================
# FILE MODELS
# ============================================

class FileResponse(BaseModel):
    """File information"""
    filename: str
    path: str
    size: int
    modified_time: str
    extension: str


class FileListResponse(BaseModel):
    """List of available files"""
    files: List[FileResponse]
    total: int
    latest_file: Optional[str] = None


class FileOpenRequest(BaseModel):
    """Request to open a file"""
    filename: str = Field(..., description="Name of file to open")
    register_number: Optional[str] = Field(None, description="Student register number")


class FileOpenResponse(BaseModel):
    """Response from opening a file"""
    filename: str
    register_number: str
    student_name: str
    subject: str
    questions_found: int
    total_questions: int
    preview: Optional[str] = None


# ============================================
# ATTENDED QUESTIONS MODELS
# ============================================

class AttendedQuestionsResponse(BaseModel):
    """List of attended and unattended questions"""
    register_number: str
    attended: List[str]
    unattended: List[str]
    attended_count: int
    total_count: int
    percentage: float


# ============================================
# GENERIC RESPONSE
# ============================================

class ApiResponse(BaseModel):
    """Generic API response"""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None


# ============================================
# HEALTH CHECK
# ============================================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: str
    database_connected: bool
    files_available: int