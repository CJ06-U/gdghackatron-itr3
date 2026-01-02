"""
Setup script to initialize the database and create necessary directories
"""
import os
import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database import engine, Base
from models import User, Teacher, Student, ExamPaper, AnswerSheet, TopicAnalysis

def setup_directories():
    """Create necessary directories"""
    directories = [
        "uploads",
        "uploads/student_uploads",
        "uploads/teacher_uploads",
        "uploads/topic_segments"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")

def setup_database():
    """Create database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    print("Setting up Student Performance Analyzer...")
    setup_directories()
    setup_database()
    print("\nSetup complete!")
    print("\nNext steps:")
    print("1. Make sure PostgreSQL is running")
    print("2. Update .env file with your database credentials")
    print("3. Run: python backend/main.py")
    print("4. Serve frontend: cd frontend && python -m http.server 8080")

