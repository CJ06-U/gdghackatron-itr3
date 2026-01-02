from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Use SQLite as fallback if PostgreSQL is not available
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # Try PostgreSQL first
    DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/student_analyzer"
    try:
        # Test PostgreSQL connection
        import psycopg2
        conn = psycopg2.connect(DATABASE_URL)
        conn.close()
    except:
        # Fallback to SQLite for development
        DATABASE_URL = "sqlite:///./student_analyzer.db"
        print("PostgreSQL not available, using SQLite database for development")

# SQLite needs check_same_thread=False
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

