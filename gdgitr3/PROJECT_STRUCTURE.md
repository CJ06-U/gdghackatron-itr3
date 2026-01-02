# Project Structure

```
gdgitr3/
├── backend/                    # FastAPI backend application
│   ├── main.py                # Main FastAPI app with all routes
│   ├── database.py           # Database connection and session
│   ├── models.py             # SQLAlchemy database models
│   ├── schemas.py            # Pydantic request/response schemas
│   ├── auth.py               # JWT authentication logic
│   ├── ai_processor.py       # AI model integration (OCR + LLM)
│   └── analytics.py          # Statistical analysis functions
│
├── frontend/                  # Frontend web application
│   ├── index.html            # Login page (student/teacher)
│   ├── student.html          # Student upload portal
│   ├── teacher.html          # Teacher dashboard
│   ├── styles/               # CSS stylesheets
│   │   ├── login.css
│   │   ├── student.css
│   │   └── teacher.css
│   └── scripts/              # JavaScript files
│       ├── login.js
│       ├── student.js
│       └── teacher.js
│
├── uploads/                  # Generated at runtime
│   ├── student_uploads/      # Student answer sheets
│   ├── teacher_uploads/      # Exam papers and ideal answers
│   └── topic_segments/       # Topic-wise text segments
│
├── requirements.txt          # Python dependencies
├── setup.py                  # Database initialization script
├── .env.example              # Environment variables template
├── .gitignore               # Git ignore rules
├── README.md                # Main documentation
├── QUICKSTART.md            # Quick setup guide
└── PROJECT_STRUCTURE.md      # This file

```

## Key Components

### Backend (FastAPI)

1. **main.py**: 
   - Authentication endpoints (login/register)
   - File upload endpoints
   - Analytics endpoints
   - Student/teacher management

2. **database.py**: 
   - PostgreSQL connection
   - SQLAlchemy session management

3. **models.py**: 
   - Teacher, Student, ExamPaper, AnswerSheet, TopicAnalysis models

4. **auth.py**: 
   - JWT token creation/verification
   - Password hashing
   - User authentication decorators

5. **ai_processor.py**: 
   - PDF text extraction (PyPDF2 + OCR)
   - Topic segmentation using Mistral-7B
   - Answer scoring against ideal answers

6. **analytics.py**: 
   - Mean, median, mode calculations
   - Topic-wise statistics
   - Most/least understood topics

### Frontend

1. **index.html**: 
   - Student login (code-based)
   - Teacher login/register

2. **student.html**: 
   - Exam paper selection
   - PDF upload interface
   - Time limit display

3. **teacher.html**: 
   - Dashboard with statistics
   - Topic analysis with graphs
   - Material upload interface
   - Student management

## Data Flow

1. **Teacher Workflow**:
   - Register → Create students → Upload exam papers → Upload ideal answers → View analytics

2. **Student Workflow**:
   - Login with code → Select exam → Upload answer sheet → Wait for processing

3. **Processing Flow**:
   - PDF uploaded → OCR extraction → Topic segmentation → Scoring → Database storage → Analytics update

## Database Schema

- **teachers**: Email, password hash, name
- **students**: Student ID, name, login code, teacher reference
- **exam_papers**: Title, file path, ideal answer path, teacher reference
- **answer_sheets**: Student reference, exam paper reference, file path, upload time
- **topic_analyses**: Answer sheet reference, topic name, score, segment text

## API Endpoints Summary

### Public
- `POST /api/register/teacher` - Teacher registration
- `POST /api/login/teacher` - Teacher login
- `POST /api/login/student` - Student login

### Teacher Only
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/topics` - List all topics
- `GET /api/topic/{name}/stats` - Topic statistics
- `POST /api/upload/exam-paper` - Upload exam paper
- `POST /api/upload/ideal-answer` - Upload ideal answer
- `POST /api/students/create` - Create student
- `GET /api/students` - List students
- `GET /api/exam-papers` - List exam papers

### Student Only
- `POST /api/upload/answer-sheet` - Upload answer sheet
- `GET /api/exam-papers/student` - List available exams

## Security Features

- JWT token-based authentication
- Password hashing with bcrypt
- Role-based access control (student/teacher)
- Time-limited student uploads (1 hour)
- File type validation (PDF only)

## AI Models Used

1. **microsoft/trocr-base-handwritten**: 
   - Handwritten text OCR
   - Converts PDF images to text

2. **mistralai/Mistral-7B-Instruct-v0.2**: 
   - Topic extraction from text
   - Answer scoring and analysis
   - Text segmentation

## Performance Considerations

- Models are lazy-loaded (loaded on first use)
- GPU acceleration supported (falls back to CPU)
- Topic segments stored in files for quick access
- Database indexes on frequently queried fields


