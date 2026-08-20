from typing import List
from pydantic import BaseModel

# Requesting for Single Question

class InterviewRequest(BaseModel):
    role: str
    difficulty: str = "Intermediate"


# Responsing for Single Question

class InterviewQuestionResponse(BaseModel):
    role: str
    difficulty: str
    question: str


# Requesting Answer

class AnswerRequest(BaseModel):
    question: str
    answer: str
    role: str


# Evaluating Response

class EvaluationResponse(BaseModel):
    technical_accuracy: int
    relevance: int
    communication: int
    completeness: int
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]
    feedback: str


# Creating Session Request

class CreateSessionRequest(BaseModel):
    role: str
    difficulty: str = "Intermediate"
    total_questions: int = 5


# Responsing Session

class SessionResponse(BaseModel):
    session_id: str
    role: str
    difficulty: str
    current_question: int
    total_questions: int
    status: str
    question: str


# Submit the Answer Request

class SubmitAnswerRequest(BaseModel):
    session_id: str
    question: str
    answer: str

# CV And JD Analysis Request   

class CVJDAnalysisRequest(BaseModel):
    resume_text: str
    job_description: str



