# Quick Start Guide

## Prerequisites Check

1. **Python 3.8+**: `python --version`
2. **PostgreSQL**: Make sure PostgreSQL is installed and running
3. **Poppler**: Required for PDF processing
   - Windows: Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases)
   - Add to PATH or place in project directory

## Quick Setup (5 minutes)

### 1. Database Setup
```bash
# Create database
createdb student_analyzer

# Or using psql:
psql -U postgres
CREATE DATABASE student_analyzer;
\q
```

### 2. Environment Setup
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration
```bash
# Create .env file (copy from .env.example if needed)
# Edit .env with your database credentials:
DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/student_analyzer
SECRET_KEY=your-random-secret-key-here
```

### 4. Initialize
```bash
python setup.py
```

### 5. Run Backend
```bash
cd backend
python main.py
# Server runs on http://localhost:8000
```

### 6. Run Frontend (in new terminal)
```bash
cd frontend
python -m http.server 8080
# Frontend available at http://localhost:8080
```

## First Use

1. **Register as Teacher**
   - Go to http://localhost:8080
   - Click "Teacher Login" tab
   - Click "Register" link
   - Create account

2. **Create Students**
   - Login as teacher
   - Go to "Upload Materials" section
   - Create students with login codes
   - Share codes with students

3. **Upload Exam Paper**
   - As teacher, go to "Upload Materials"
   - Upload exam paper PDF
   - Upload ideal answer sheet (optional but recommended)

4. **Student Upload**
   - Student logs in with code
   - Selects exam paper
   - Uploads answer sheet PDF
   - Waits for processing

5. **View Analytics**
   - Teacher goes to Dashboard
   - Views statistics and graphs
   - Checks individual topics

## Troubleshooting

### Database Connection Error
- Check PostgreSQL is running: `pg_isready`
- Verify credentials in `.env`
- Check database exists: `psql -l | grep student_analyzer`

### Model Download Issues
- First run will download ~14GB of models
- Ensure stable internet connection
- Models cached in `~/.cache/huggingface/`

### Memory Errors
- Reduce batch size in `ai_processor.py`
- Use CPU mode (slower but uses less memory)
- Process one answer sheet at a time

### PDF Processing Errors
- Ensure Poppler is installed and in PATH
- Check PDF is not corrupted
- Try with a simpler PDF first

## API Testing

Visit http://localhost:8000/docs for interactive API documentation.

## Default Ports

- Backend: 8000
- Frontend: 8080
- Database: 5432 (PostgreSQL default)


