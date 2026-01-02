# Student Performance Analyzer

A comprehensive tool for analyzing student performance and understanding of topics using AI-powered processing of exam answer sheets.

## Features

- **Student Portal**: Students can login using codes provided by teachers and upload PDF answer sheets (1-hour time limit)
- **Teacher Dashboard**: Comprehensive analytics including mean, median, mode, and topic-wise analysis
- **AI-Powered Processing**: 
  - OCR using Microsoft TrOCR for handwritten text extraction
  - Topic segmentation using Mistral-7B-Instruct
  - Automatic scoring and analysis
- **Analytics**: 
  - Overall statistics (mean, median, mode)
  - Topic-wise performance analysis
  - Most/least understood topics
  - Interactive graphs and charts

## Tech Stack

### Backend
- FastAPI (Python web framework)
- PostgreSQL (Database)
- SQLAlchemy (ORM)
- JWT (Authentication)
- Hugging Face Transformers (AI models)

### Frontend
- HTML5, CSS3
- JavaScript (TypeScript-ready)
- Chart.js (Data visualization)

### AI Models
- `microsoft/trocr-base-handwritten` - OCR for handwritten text
- `mistralai/Mistral-7B-Instruct-v0.2` - Text processing and topic extraction

## Setup Instructions

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Node.js (optional, for TypeScript compilation)
- CUDA-capable GPU (recommended for AI models, but CPU works)
- Poppler (required for PDF to image conversion)
  - Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases
  - Linux: `sudo apt-get install poppler-utils`
  - macOS: `brew install poppler`

### Installation

1. **Clone the repository**
   ```bash
   cd gdgitr3
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**
   ```bash
   # Create database
   createdb student_analyzer
   
   # Or using psql:
   psql -U postgres
   CREATE DATABASE student_analyzer;
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

6. **Initialize database and directories**
   ```bash
   python setup.py
   ```

7. **Run the backend server**
   ```bash
   cd backend
   python main.py
   # Or: uvicorn main:app --reload
   ```

8. **Serve the frontend**
   ```bash
   # Option 1: Using Python's HTTP server
   cd frontend
   python -m http.server 8080
   
   # Option 2: Using any web server
   # Serve the frontend directory on port 8080
   ```

9. **Access the application**
   - Frontend: http://localhost:8080
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Usage

### For Teachers

1. **Register/Login**
   - Go to the login page
   - Click "Teacher Login" tab
   - Register a new account or login with existing credentials

2. **Create Students**
   - Navigate to "Upload Materials" section
   - Create students with unique IDs and login codes
   - Share login codes with students

3. **Upload Materials**
   - Upload exam papers (PDF)
   - Upload ideal answer sheets for comparison
   - Upload text materials (optional)

4. **View Analytics**
   - Dashboard shows overall statistics
   - Topics section shows individual topic analysis
   - Interactive graphs for performance visualization

### For Students

1. **Login**
   - Enter the login code provided by your teacher
   - You have 1 hour from first login to upload your answer sheet

2. **Upload Answer Sheet**
   - Select the exam paper
   - Upload your PDF answer sheet
   - Wait for processing (may take a few minutes)

## API Endpoints

### Authentication
- `POST /api/register/teacher` - Register new teacher
- `POST /api/login/teacher` - Teacher login
- `POST /api/login/student` - Student login (code-based)

### Student Endpoints
- `POST /api/upload/answer-sheet` - Upload answer sheet (requires student token)

### Teacher Endpoints
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/topics` - Get all topics
- `GET /api/topic/{topic_name}/stats` - Get topic-specific statistics
- `POST /api/upload/exam-paper` - Upload exam paper
- `POST /api/upload/ideal-answer` - Upload ideal answer sheet
- `POST /api/students/create` - Create new student
- `GET /api/students` - Get all students
- `GET /api/exam-papers` - Get all exam papers

## Database Schema

- **teachers**: Teacher accounts and credentials
- **students**: Student accounts with login codes
- **exam_papers**: Exam papers uploaded by teachers
- **answer_sheets**: Student answer sheet uploads
- **topic_analyses**: Topic-wise analysis and scores

## File Structure

```
gdgitr3/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # Authentication logic
│   ├── ai_processor.py      # AI model integration
│   └── analytics.py         # Analytics calculations
├── frontend/
│   ├── index.html           # Login page
│   ├── student.html         # Student portal
│   ├── teacher.html         # Teacher dashboard
│   ├── styles/              # CSS files
│   └── scripts/             # JavaScript files
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md                # This file
```

## Configuration

### Environment Variables (.env)

```env
DATABASE_URL=postgresql://user:password@localhost:5432/student_analyzer
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

## Notes

- The AI models are large and will be downloaded on first use (~14GB for Mistral-7B)
- Processing answer sheets may take several minutes depending on PDF size
- GPU acceleration is recommended for faster processing
- The 1-hour upload limit for students starts from first login

## Troubleshooting

1. **Database connection errors**: Check PostgreSQL is running and credentials in .env
2. **Model download issues**: Ensure stable internet connection for first-time model downloads
3. **Memory errors**: Reduce batch size or use CPU mode for AI models
4. **CORS errors**: Check backend CORS settings match frontend URL

## License

This project is provided as-is for educational purposes.

