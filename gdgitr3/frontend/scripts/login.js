const API_BASE_URL = 'http://localhost:8000/api';

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tab = btn.dataset.tab;
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        
        if (tab === 'student') {
            document.getElementById('student-login').classList.add('active');
        } else {
            document.getElementById('teacher-login').classList.add('active');
        }
    });
});

// Register/Login toggle
document.getElementById('register-link')?.addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('teacher-login').style.display = 'none';
    document.getElementById('teacher-register').style.display = 'block';
});

document.getElementById('login-link')?.addEventListener('click', (e) => {
    e.preventDefault();
    document.getElementById('teacher-register').style.display = 'none';
    document.getElementById('teacher-login').style.display = 'block';
});

// Student login
document.getElementById('student-login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const code = document.getElementById('student-code').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/login/student`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Login failed');
        }
        
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_type', 'student');
        window.location.href = 'student.html';
    } catch (error) {
        alert('Login failed: ' + error.message);
    }
});

// Teacher login
document.getElementById('teacher-login-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('teacher-email').value;
    const password = document.getElementById('teacher-password').value;
    
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    
    try {
        const response = await fetch(`${API_BASE_URL}/login/teacher`, {
            method: 'POST',
            body: formData,
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Login failed');
        }
        
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_type', 'teacher');
        window.location.href = 'teacher.html';
    } catch (error) {
        alert('Login failed: ' + error.message);
    }
});

// Teacher register
document.getElementById('teacher-register-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const name = document.getElementById('reg-name').value;
    const email = document.getElementById('reg-email').value;
    const password = document.getElementById('reg-password').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/register/teacher`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ name, email, password }),
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Registration failed');
        }
        
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user_type', 'teacher');
        window.location.href = 'teacher.html';
    } catch (error) {
        alert('Registration failed: ' + error.message);
    }
});


