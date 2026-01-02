from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class Teacher(Base):
    __tablename__ = "teachers"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    students = relationship("Student", back_populates="teacher")
    exam_papers = relationship("ExamPaper", back_populates="teacher")

class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    login_code = Column(String, unique=True, index=True, nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    upload_start_time = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    teacher = relationship("Teacher", back_populates="students")
    answer_sheets = relationship("AnswerSheet", back_populates="student")

class ExamPaper(Base):
    __tablename__ = "exam_papers"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    ideal_answer_path = Column(String, nullable=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    teacher = relationship("Teacher", back_populates="exam_papers")
    answer_sheets = relationship("AnswerSheet", back_populates="exam_paper")

class AnswerSheet(Base):
    __tablename__ = "answer_sheets"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    exam_paper_id = Column(Integer, ForeignKey("exam_papers.id"), nullable=False)
    file_path = Column(String, nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    student = relationship("Student", back_populates="answer_sheets")
    exam_paper = relationship("ExamPaper", back_populates="answer_sheets")
    topic_analyses = relationship("TopicAnalysis", back_populates="answer_sheet")

class TopicAnalysis(Base):
    __tablename__ = "topic_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    answer_sheet_id = Column(Integer, ForeignKey("answer_sheets.id"), nullable=False)
    topic = Column(String, nullable=False, index=True)
    score = Column(Float, nullable=False)
    segment_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    answer_sheet = relationship("AnswerSheet", back_populates="topic_analyses")


