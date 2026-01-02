from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict
from datetime import datetime

class StudentLogin(BaseModel):
    code: str

class TeacherLogin(BaseModel):
    email: str
    password: str

class StudentCreate(BaseModel):
    student_id: str
    name: str
    login_code: str

class TeacherCreate(BaseModel):
    email: EmailStr
    name: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class AnswerSheetUpload(BaseModel):
    exam_paper_id: int

class TopicStats(BaseModel):
    topic: str
    mean: float
    median: float
    mode: Optional[float]
    min_score: float
    max_score: float
    count: int

class DashboardStats(BaseModel):
    overall_mean: float
    overall_median: float
    overall_mode: Optional[float]
    most_understood_topics: List[str]
    least_understood_topics: List[str]
    topic_stats: List[TopicStats]
    total_students: int
    total_answer_sheets: int


