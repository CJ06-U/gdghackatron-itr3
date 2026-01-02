const API_BASE_URL = 'http://localhost:8000/api';

// Check authentication
const token = localStorage.getItem('token');
const userType = localStorage.getItem('user_type');

if (!token || userType !== 'student') {
    window.location.href = 'index.html';
}

// Logout
document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user_type');
    window.location.href = 'index.html';
});

// Load exam papers
async function loadExamPapers() {
    try {
        const response = await fetch(`${API_BASE_URL}/exam-papers/student`, {
            headers: {
                'Authorization': `Bearer ${token}`,
            },
        });
        
        if (response.ok) {
            const data = await response.json();
            const select = document.getElementById('exam-paper-select');
            select.innerHTML = '<option value="">Select exam paper...</option>';
            data.exam_papers.forEach(paper => {
                const option = document.createElement('option');
                option.value = paper.id;
                option.textContent = paper.title;
                select.appendChild(option);
            });
        } else {
            document.getElementById('exam-paper-select').innerHTML = '<option value="">No exams available</option>';
        }
    } catch (error) {
        console.error('Error loading exam papers:', error);
        document.getElementById('exam-paper-select').innerHTML = '<option value="">Error loading exams</option>';
    }
}

// File upload handling
const fileInput = document.getElementById('pdf-file');
const fileName = document.getElementById('file-name');
const fileUploadArea = document.getElementById('file-upload-area');

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        fileName.textContent = `Selected: ${e.target.files[0].name}`;
    }
});

fileUploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    fileUploadArea.style.background = '#f0f2ff';
});

fileUploadArea.addEventListener('dragleave', () => {
    fileUploadArea.style.background = '#f8f9ff';
});

fileUploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    fileUploadArea.style.background = '#f8f9ff';
    if (e.dataTransfer.files.length > 0) {
        fileInput.files = e.dataTransfer.files;
        fileName.textContent = `Selected: ${e.dataTransfer.files[0].name}`;
    }
});

// Upload form
document.getElementById('upload-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const examPaperId = document.getElementById('exam-paper-select').value;
    const file = fileInput.files[0];
    
    if (!file) {
        alert('Please select a PDF file');
        return;
    }
    
    if (!examPaperId) {
        alert('Please select an exam paper');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('exam_paper_id', examPaperId);
    
    const uploadBtn = document.getElementById('upload-btn');
    const statusDiv = document.getElementById('upload-status');
    
    uploadBtn.disabled = true;
    uploadBtn.textContent = 'Uploading...';
    statusDiv.className = 'status-message info';
    statusDiv.textContent = 'Uploading and processing your answer sheet. This may take a few minutes...';
    statusDiv.style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE_URL}/upload/answer-sheet`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
            },
            body: formData,
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }
        
        const data = await response.json();
        statusDiv.className = 'status-message success';
        statusDiv.textContent = 'Answer sheet uploaded and processed successfully!';
        
        // Reset form
        document.getElementById('upload-form').reset();
        fileName.textContent = '';
    } catch (error) {
        statusDiv.className = 'status-message error';
        statusDiv.textContent = 'Upload failed: ' + error.message;
    } finally {
        uploadBtn.disabled = false;
        uploadBtn.textContent = 'Upload Answer Sheet';
    }
});

// Time remaining display
function updateTimeRemaining() {
    // This would need to be fetched from the backend
    // For now, we'll show a placeholder
    const timeDiv = document.getElementById('time-remaining');
    timeDiv.textContent = 'Time remaining: Calculating...';
}

// Initialize
loadExamPapers();
updateTimeRemaining();

