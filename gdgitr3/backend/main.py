from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
import os
from pathlib import Path

from database import SessionLocal, engine, Base
from models import User, Student, Teacher, ExamPaper, AnswerSheet, TopicAnalysis
from schemas import (
    StudentLogin, TeacherLogin, StudentCreate, TeacherCreate,
    Token, AnswerSheetUpload, TopicStats, DashboardStats
)
from auth import (
    create_access_token, verify_token, get_password_hash,
    verify_password, get_current_user, get_current_student, get_current_teacher
)
from ai_processor import process_answer_sheet, extract_topics_from_text
from analytics import calculate_statistics, get_topic_analytics

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Student Performance Analyzer")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Create upload directories
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
STUDENT_UPLOADS = UPLOAD_DIR / "student_uploads"
STUDENT_UPLOADS.mkdir(exist_ok=True)
TEACHER_UPLOADS = UPLOAD_DIR / "teacher_uploads"
TEACHER_UPLOADS.mkdir(exist_ok=True)
TOPIC_SEGMENTS = UPLOAD_DIR / "topic_segments"
TOPIC_SEGMENTS.mkdir(exist_ok=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/register/teacher", response_model=Token)
async def register_teacher(teacher_data: TeacherCreate, db: Session = Depends(get_db)):
    """Register a new teacher"""
    # Check if teacher already exists
    existing = db.query(Teacher).filter(Teacher.email == teacher_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Teacher already exists")
    
    hashed_password = get_password_hash(teacher_data.password)
    teacher = Teacher(
        email=teacher_data.email,
        name=teacher_data.name,
        hashed_password=hashed_password
    )
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    
    access_token = create_access_token(data={"sub": teacher.email, "type": "teacher"})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/login/teacher", response_model=Token)
async def login_teacher(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Teacher login"""
    teacher = db.query(Teacher).filter(Teacher.email == form_data.username).first()
    if not teacher or not verify_password(form_data.password, teacher.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": teacher.email, "type": "teacher"})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/login/student", response_model=Token)
async def login_student(login_data: StudentLogin, db: Session = Depends(get_db)):
    """Student login using code"""
    student = db.query(Student).filter(Student.login_code == login_data.code).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid login code",
        )
    
    # Check if student has upload time limit
    if student.upload_start_time:
        time_elapsed = datetime.utcnow() - student.upload_start_time
        if time_elapsed > timedelta(hours=1):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Upload time limit (1 hour) has expired",
            )
    
    access_token = create_access_token(data={"sub": student.student_id, "type": "student"})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/students/create")
async def create_student(student_data: StudentCreate, db: Session = Depends(get_db), current_teacher: Teacher = Depends(get_current_teacher)):
    """Create a new student (teacher only)"""
    student = Student(
        student_id=student_data.student_id,
        name=student_data.name,
        login_code=student_data.login_code,
        teacher_id=current_teacher.id
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return {"message": "Student created successfully", "student_id": student.student_id}

@app.get("/api/me")
async def read_users_me(current_user: dict = Depends(get_current_user)):
    return current_user

@app.post("/api/upload/answer-sheet")
async def upload_answer_sheet(
    file: UploadFile = File(...),
    exam_paper_id: int = Form(...),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """Upload answer sheet (student only, 1 hour limit)"""
    # Check time limit
    if current_student.upload_start_time:
        time_elapsed = datetime.utcnow() - current_student.upload_start_time
        if time_elapsed > timedelta(hours=1):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Upload time limit (1 hour) has expired",
            )
    else:
        # Set upload start time
        current_student.upload_start_time = datetime.utcnow()
        db.commit()
    
    # Check file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Save file
    file_path = STUDENT_UPLOADS / f"{current_student.student_id}_{datetime.utcnow().timestamp()}.pdf"
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Process answer sheet with AI
    try:
        topics_data = await process_answer_sheet(str(file_path), exam_paper_id, db)
        
        # Create answer sheet record
        answer_sheet = AnswerSheet(
            student_id=current_student.id,
            exam_paper_id=exam_paper_id,
            file_path=str(file_path),
            uploaded_at=datetime.utcnow()
        )
        db.add(answer_sheet)
        db.commit()
        db.refresh(answer_sheet)
        
        # Store topic analysis
        for topic, score in topics_data.items():
            topic_analysis = TopicAnalysis(
                answer_sheet_id=answer_sheet.id,
                topic=topic,
                score=score
            )
            db.add(topic_analysis)
        
        db.commit()
        
        return {"message": "Answer sheet uploaded and processed successfully", "topics": topics_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing answer sheet: {str(e)}")

@app.post("/api/upload/exam-paper")
async def upload_exam_paper(
    file: UploadFile = File(...),
    title: str = Form(...),
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Upload exam paper (teacher only)"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    file_path = TEACHER_UPLOADS / f"exam_{datetime.utcnow().timestamp()}.pdf"
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    exam_paper = ExamPaper(
        title=title,
        file_path=str(file_path),
        teacher_id=current_teacher.id,
        uploaded_at=datetime.utcnow()
    )
    db.add(exam_paper)
    db.commit()
    db.refresh(exam_paper)
    
    return {"message": "Exam paper uploaded successfully", "exam_paper_id": exam_paper.id}

@app.post("/api/upload/ideal-answer")
async def upload_ideal_answer(
    file: UploadFile = File(...),
    exam_paper_id: int = Form(...),
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Upload ideal answer sheet (teacher only)"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    file_path = TEACHER_UPLOADS / f"ideal_{exam_paper_id}_{datetime.utcnow().timestamp()}.pdf"
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    exam_paper = db.query(ExamPaper).filter(ExamPaper.id == exam_paper_id).first()
    if exam_paper:
        exam_paper.ideal_answer_path = str(file_path)
        db.commit()
    
    return {"message": "Ideal answer uploaded successfully"}

@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    exam_paper_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get dashboard statistics (teacher only)"""
    stats = await calculate_statistics(current_teacher.id, exam_paper_id, db)
    return stats

@app.get("/api/topics")
async def get_topics(
    exam_paper_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get all topics for an exam paper"""
    query = db.query(TopicAnalysis.topic).distinct()
    if exam_paper_id:
        query = query.join(AnswerSheet).filter(AnswerSheet.exam_paper_id == exam_paper_id)
    
    topics = [row[0] for row in query.all()]
    return {"topics": topics}

@app.get("/api/topic/{topic_name}/stats")
async def get_topic_stats(
    topic_name: str,
    exam_paper_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get statistics for a specific topic"""
    stats = await get_topic_analytics(topic_name, current_teacher.id, exam_paper_id, db)
    return stats

@app.get("/api/exam-papers")
async def get_exam_papers(
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get all exam papers for the teacher"""
    papers = db.query(ExamPaper).filter(ExamPaper.teacher_id == current_teacher.id).all()
    return {"exam_papers": [{"id": p.id, "title": p.title, "uploaded_at": p.uploaded_at} for p in papers]}

@app.get("/api/exam-papers/student")
async def get_exam_papers_student(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student)
):
    """Get all exam papers available for the student"""
    # Get exam papers from student's teacher
    papers = db.query(ExamPaper).filter(ExamPaper.teacher_id == current_student.teacher_id).all()
    return {"exam_papers": [{"id": p.id, "title": p.title, "uploaded_at": p.uploaded_at} for p in papers]}

@app.get("/api/students")
async def get_students(
    db: Session = Depends(get_db),
    current_teacher: Teacher = Depends(get_current_teacher)
):
    """Get all students for the teacher"""
    students = db.query(Student).filter(Student.teacher_id == current_teacher.id).all()
    return {"students": [{"id": s.id, "student_id": s.student_id, "name": s.name, "login_code": s.login_code} for s in students]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

