const API_BASE_URL = 'http://localhost:8000/api';

// Check authentication
const token = localStorage.getItem('token');
const userType = localStorage.getItem('user_type');

if (!token || userType !== 'teacher') {
    window.location.href = 'index.html';
}

// Logout
document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user_type');
    window.location.href = 'index.html';
});

// Navigation
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const section = btn.dataset.section;
        
        // Update active nav button
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active section
        document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
        document.getElementById(`${section}-section`).classList.add('active');
        
        // Load section data
        if (section === 'dashboard') {
            loadDashboard();
        } else if (section === 'topics') {
            loadTopics();
        } else if (section === 'students') {
            loadStudents();
        }
    });
});

// API helper
async function apiCall(endpoint, options = {}) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers: {
            'Authorization': `Bearer ${token}`,
            ...options.headers,
        },
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Request failed');
    }
    
    return response.json();
}

// Load dashboard
let overallChart = null;

async function loadDashboard(examPaperId = null) {
    try {
        const url = examPaperId 
            ? `/dashboard/stats?exam_paper_id=${examPaperId}`
            : '/dashboard/stats';
        const stats = await apiCall(url);
        
        // Update stats
        document.getElementById('overall-mean').textContent = stats.overall_mean.toFixed(2);
        document.getElementById('overall-median').textContent = stats.overall_median.toFixed(2);
        document.getElementById('overall-mode').textContent = stats.overall_mode?.toFixed(2) || 'N/A';
        document.getElementById('total-students').textContent = stats.total_students;
        
        // Update topics
        const mostUnderstood = document.getElementById('most-understood');
        mostUnderstood.innerHTML = '';
        stats.most_understood_topics.forEach(topic => {
            const li = document.createElement('li');
            li.textContent = topic;
            mostUnderstood.appendChild(li);
        });
        
        const leastUnderstood = document.getElementById('least-understood');
        leastUnderstood.innerHTML = '';
        stats.least_understood_topics.forEach(topic => {
            const li = document.createElement('li');
            li.textContent = topic;
            leastUnderstood.appendChild(li);
        });
        
        // Update chart
        const ctx = document.getElementById('overall-chart').getContext('2d');
        if (overallChart) {
            overallChart.destroy();
        }
        
        const scores = stats.topic_stats.flatMap(ts => {
            // Approximate distribution from mean
            return Array(ts.count).fill(ts.mean);
        });
        
        // Create histogram buckets
        const buckets = Array(10).fill(0);
        scores.forEach(score => {
            const bucket = Math.min(Math.floor(score / 10), 9);
            buckets[bucket]++;
        });
        
        overallChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: Array.from({length: 10}, (_, i) => `${i*10}-${(i+1)*10}`),
                datasets: [{
                    label: 'Score Distribution',
                    data: buckets,
                    backgroundColor: 'rgba(102, 126, 234, 0.5)',
                    borderColor: 'rgba(102, 126, 234, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

// Load topics
async function loadTopics(examPaperId = null) {
    try {
        const url = examPaperId 
            ? `/topics?exam_paper_id=${examPaperId}`
            : '/topics';
        const data = await apiCall(url);
        
        const topicsNav = document.getElementById('topics-nav');
        topicsNav.innerHTML = '';
        
        data.topics.forEach(topic => {
            const btn = document.createElement('button');
            btn.className = 'topic-btn';
            btn.textContent = topic;
            btn.addEventListener('click', () => loadTopicDetails(topic, examPaperId));
            topicsNav.appendChild(btn);
        });
    } catch (error) {
        console.error('Error loading topics:', error);
    }
}

// Load topic details
let topicChart = null;

async function loadTopicDetails(topicName, examPaperId = null) {
    try {
        // Update active button
        document.querySelectorAll('.topic-btn').forEach(btn => {
            btn.classList.remove('active');
            if (btn.textContent === topicName) {
                btn.classList.add('active');
            }
        });
        
        const url = examPaperId
            ? `/topic/${encodeURIComponent(topicName)}/stats?exam_paper_id=${examPaperId}`
            : `/topic/${encodeURIComponent(topicName)}/stats`;
        const stats = await apiCall(url);
        
        const detailsDiv = document.getElementById('topic-details');
        detailsDiv.innerHTML = `
            <h3>${topicName}</h3>
            <div class="topic-stats">
                <div class="topic-stat-card">
                    <h4>Mean</h4>
                    <p>${stats.mean.toFixed(2)}</p>
                </div>
                <div class="topic-stat-card">
                    <h4>Median</h4>
                    <p>${stats.median.toFixed(2)}</p>
                </div>
                <div class="topic-stat-card">
                    <h4>Mode</h4>
                    <p>${stats.mode?.toFixed(2) || 'N/A'}</p>
                </div>
                <div class="topic-stat-card">
                    <h4>Min</h4>
                    <p>${stats.min.toFixed(2)}</p>
                </div>
                <div class="topic-stat-card">
                    <h4>Max</h4>
                    <p>${stats.max.toFixed(2)}</p>
                </div>
                <div class="topic-stat-card">
                    <h4>Count</h4>
                    <p>${stats.count}</p>
                </div>
            </div>
            <div class="chart-container">
                <canvas id="topic-chart"></canvas>
            </div>
        `;
        
        // Create chart
        const ctx = document.getElementById('topic-chart').getContext('2d');
        if (topicChart) {
            topicChart.destroy();
        }
        
        topicChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Mean', 'Median', 'Min', 'Max'],
                datasets: [{
                    label: 'Score',
                    data: [stats.mean, stats.median, stats.min, stats.max],
                    backgroundColor: [
                        'rgba(102, 126, 234, 0.5)',
                        'rgba(118, 75, 162, 0.5)',
                        'rgba(255, 99, 132, 0.5)',
                        'rgba(54, 162, 235, 0.5)'
                    ],
                    borderColor: [
                        'rgba(102, 126, 234, 1)',
                        'rgba(118, 75, 162, 1)',
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } catch (error) {
        console.error('Error loading topic details:', error);
    }
}

// Load students
async function loadStudents() {
    try {
        const data = await apiCall('/students');
        const studentsList = document.getElementById('students-list');
        studentsList.innerHTML = '';
        
        data.students.forEach(student => {
            const card = document.createElement('div');
            card.className = 'student-card';
            card.innerHTML = `
                <h3>${student.name}</h3>
                <p><strong>Student ID:</strong> ${student.student_id}</p>
                <p><strong>Login Code:</strong> ${student.login_code}</p>
            `;
            studentsList.appendChild(card);
        });
    } catch (error) {
        console.error('Error loading students:', error);
    }
}

// Load exam papers for filter
async function loadExamPapers() {
    try {
        const data = await apiCall('/exam-papers');
        const select = document.getElementById('exam-filter');
        select.innerHTML = '<option value="">All Exams</option>';
        
        data.exam_papers.forEach(paper => {
            const option = document.createElement('option');
            option.value = paper.id;
            option.textContent = paper.title;
            select.appendChild(option);
        });
        
        // Also populate ideal answer select
        const idealSelect = document.getElementById('ideal-exam-select');
        idealSelect.innerHTML = '<option value="">Select exam...</option>';
        data.exam_papers.forEach(paper => {
            const option = document.createElement('option');
            option.value = paper.id;
            option.textContent = paper.title;
            idealSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading exam papers:', error);
    }
}

// Exam filter
document.getElementById('exam-filter').addEventListener('change', (e) => {
    const examPaperId = e.target.value ? parseInt(e.target.value) : null;
    loadDashboard(examPaperId);
    loadTopics(examPaperId);
});

// Upload exam paper
document.getElementById('exam-paper-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const title = document.getElementById('exam-title').value;
    const file = document.getElementById('exam-paper-file').files[0];
    
    if (!file) {
        alert('Please select a PDF file');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    
    try {
        await apiCall('/upload/exam-paper', {
            method: 'POST',
            body: formData,
        });
        alert('Exam paper uploaded successfully!');
        document.getElementById('exam-paper-form').reset();
        loadExamPapers();
    } catch (error) {
        alert('Upload failed: ' + error.message);
    }
});

// Upload ideal answer
document.getElementById('ideal-answer-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const examPaperId = document.getElementById('ideal-exam-select').value;
    const file = document.getElementById('ideal-answer-file').files[0];
    
    if (!file || !examPaperId) {
        alert('Please select an exam paper and PDF file');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('exam_paper_id', examPaperId);
    
    try {
        await apiCall('/upload/ideal-answer', {
            method: 'POST',
            body: formData,
        });
        alert('Ideal answer uploaded successfully!');
        document.getElementById('ideal-answer-form').reset();
    } catch (error) {
        alert('Upload failed: ' + error.message);
    }
});

// Create student
document.getElementById('create-student-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const studentId = document.getElementById('student-id').value;
    const name = document.getElementById('student-name').value;
    const loginCode = document.getElementById('login-code').value;
    
    try {
        await apiCall('/students/create', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                student_id: studentId,
                name: name,
                login_code: loginCode,
            }),
        });
        alert('Student created successfully!');
        document.getElementById('create-student-form').reset();
        loadStudents();
    } catch (error) {
        alert('Failed to create student: ' + error.message);
    }
});

// Initialize
loadDashboard();
loadTopics();
loadStudents();
loadExamPapers();

