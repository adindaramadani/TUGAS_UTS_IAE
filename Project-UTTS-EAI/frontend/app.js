// ===== START OF APP.JS =====

const API_BASE_URL = 'http://localhost:5000/api';

// State Management
let currentUser = null;

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupEventListeners();
    loadCourses();
    setupScrollAnimations();
});

// Setup Event Listeners
function setupEventListeners() {
    // Navigation
    document.getElementById('loginLink').addEventListener('click', (e) => {
        e.preventDefault();
        openModal('loginModal');
    });

    document.getElementById('registerLink').addEventListener('click', (e) => {
        e.preventDefault();
        openModal('registerModal');
    });

    document.getElementById('logoutLink').addEventListener('click', (e) => {
        e.preventDefault();
        handleLogout();
    });

    // Profile avatar click handled in HTML onclick

    // Mobile menu
    document.getElementById('mobileMenuToggle').addEventListener('click', () => {
        document.getElementById('navLinks').classList.toggle('active');
    });

    // Close modal on outside click
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal(modal.id);
            }
        });
    });

    // Navbar scroll effect
    window.addEventListener('scroll', () => {
        const navbar = document.getElementById('navbar');
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
}

// Authentication
async function handleRegister(e) {
    e.preventDefault();
    showLoading();

    const data = {
        username: document.getElementById('registerUsername').value,
        email: document.getElementById('registerEmail').value,
        full_name: document.getElementById('registerFullName').value,
        password: document.getElementById('registerPassword').value,
        role: document.getElementById('registerRole').value
    };

    try {
        const response = await fetch(`${API_BASE_URL}/users/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();
        hideLoading();

        if (response.ok) {
            showToast('Registrasi berhasil! Silakan login.', 'success');
            closeModal('registerModal');
            document.getElementById('registerForm').reset();
            setTimeout(() => openModal('loginModal'), 500);
        } else {
            showToast(result.error || 'Registrasi gagal', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan. Pastikan semua service berjalan.', 'error');
        console.error('Register error:', error);
    }
}

async function handleLogin(e) {
    e.preventDefault();
    showLoading();

    const data = {
        username: document.getElementById('loginUsername').value,
        password: document.getElementById('loginPassword').value
    };

    try {
        const response = await fetch(`${API_BASE_URL}/users/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();
        hideLoading();

        if (response.ok) {
            currentUser = result.user;
            localStorage.setItem('currentUser', JSON.stringify(currentUser));
            showToast('Login berhasil!', 'success');
            closeModal('loginModal');
            document.getElementById('loginForm').reset();
            updateUI();
            if (currentUser.role === 'student') {
                loadMyCourses();
            }
        } else {
            showToast(result.error || 'Login gagal', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan. Pastikan semua service berjalan.', 'error');
        console.error('Login error:', error);
    }
}

function handleLogout() {
    currentUser = null;
    localStorage.removeItem('currentUser');
    showToast('Anda telah logout', 'success');
    updateUI();
    document.getElementById('enrollmentsGrid').innerHTML = '';
}

function checkAuth() {
    const savedUser = localStorage.getItem('currentUser');
    if (savedUser) {
        currentUser = JSON.parse(savedUser);
        updateUI();
        if (currentUser.role === 'student') {
            loadMyCourses();
        }
    }
}

function updateUI() {
    const loginLink = document.getElementById('loginLink');
    const registerLink = document.getElementById('registerLink');
    const logoutLink = document.getElementById('logoutLink');
    const profileAvatarContainer = document.getElementById('profileAvatarContainer');
    const userInfo = document.getElementById('userInfo');
    const myCoursesLink = document.getElementById('myCoursesLink');

    if (currentUser) {
        loginLink.style.display = 'none';
        registerLink.style.display = 'none';
        logoutLink.style.display = 'block';
        profileAvatarContainer.style.display = 'block';
        userInfo.style.display = 'block';
        userInfo.textContent = `👤 ${currentUser.full_name || currentUser.username}`;
        
        // Update profile avatar with initials
        updateProfileAvatar();
        
        if (currentUser.role === 'student') {
            myCoursesLink.style.display = 'block';
        }
    } else {
        loginLink.style.display = 'block';
        registerLink.style.display = 'block';
        logoutLink.style.display = 'none';
        profileAvatarContainer.style.display = 'none';
        userInfo.style.display = 'none';
        myCoursesLink.style.display = 'none';
    }
}

function updateProfileAvatar() {
    if (!currentUser) return;
    
    const profileAvatar = document.getElementById('profileAvatar');
    const profileInitials = document.getElementById('profileInitials');
    
    // Get initials from full_name or username
    let initials = '';
    if (currentUser.full_name) {
        const names = currentUser.full_name.trim().split(' ');
        if (names.length >= 2) {
            initials = (names[0][0] + names[names.length - 1][0]).toUpperCase();
        } else if (names.length === 1) {
            initials = names[0].substring(0, 2).toUpperCase();
        }
    }
    
    // Fallback to username if no full_name
    if (!initials && currentUser.username) {
        initials = currentUser.username.substring(0, 2).toUpperCase();
    }
    
    // Set initials
    profileInitials.textContent = initials;
    
    // Generate color based on initials (consistent color for same initials)
    const colors = [
        'linear-gradient(135deg, #6366f1, #8b5cf6)',
        'linear-gradient(135deg, #ec4899, #f43f5e)',
        'linear-gradient(135deg, #10b981, #059669)',
        'linear-gradient(135deg, #f59e0b, #d97706)',
        'linear-gradient(135deg, #3b82f6, #2563eb)',
        'linear-gradient(135deg, #8b5cf6, #7c3aed)',
        'linear-gradient(135deg, #ec4899, #db2777)',
        'linear-gradient(135deg, #14b8a6, #0d9488)'
    ];
    
    // Simple hash function to get consistent color
    let hash = 0;
    for (let i = 0; i < initials.length; i++) {
        hash = initials.charCodeAt(i) + ((hash << 5) - hash);
    }
    const colorIndex = Math.abs(hash) % colors.length;
    profileAvatar.style.background = colors[colorIndex];
}

// Courses
async function loadCourses() {
    showLoading();
    const category = document.getElementById('categoryFilter').value;
    const level = document.getElementById('levelFilter').value;

    let url = `${API_BASE_URL}/courses`;
    const params = new URLSearchParams();
    if (category) params.append('category', category);
    if (level) params.append('level', level);
    if (params.toString()) url += '?' + params.toString();

    try {
        const response = await fetch(url);
        const result = await response.json();
        hideLoading();

        if (response.ok) {
            displayCourses(result.courses || []);
        } else {
            showToast('Gagal memuat kursus', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan. Pastikan service berjalan.', 'error');
        console.error('Load courses error:', error);
    }
}

function displayCourses(courses) {
    const grid = document.getElementById('coursesGrid');
    
    if (courses.length === 0) {
        grid.innerHTML = '<p style="text-align: center; grid-column: 1/-1; color: var(--text-secondary);">Tidak ada kursus ditemukan.</p>';
        return;
    }

    grid.innerHTML = courses.map(course => `
        <div class="course-card fade-in">
            <div class="course-image">📚</div>
            <div class="course-content">
                <h3 class="course-title">${course.title}</h3>
                <p class="course-description">${course.description || 'Tidak ada deskripsi'}</p>
                <div class="course-meta">
                    <span>${course.category || 'Umum'}</span>
                    <span>${course.level || 'beginner'}</span>
                </div>
                <div class="course-price">Rp ${formatPrice(course.price || 0)}</div>
                <div class="course-footer">
                    ${currentUser && currentUser.role === 'student' 
                        ? `<button class="btn btn-primary btn-small" onclick="enrollCourse(${course.id}, ${course.price})">Daftar</button>`
                        : '<button class="btn btn-outline btn-small" onclick="showToast(\'Silakan login sebagai student untuk mendaftar\', \'error\')">Daftar</button>'
                    }
                    <button class="btn btn-outline btn-small" onclick="viewCourseDetails(${course.id})">Detail</button>
                </div>
            </div>
        </div>
    `).join('');
}

async function enrollCourse(courseId, price) {
    if (!currentUser) {
        showToast('Silakan login terlebih dahulu', 'error');
        openModal('loginModal');
        return;
    }

    if (!confirm(`Apakah Anda yakin ingin mendaftar kursus ini? Harga: Rp ${formatPrice(price)}`)) {
        return;
    }

    showLoading();

    try {
        // Create payment first
        const paymentResponse = await fetch(`${API_BASE_URL}/payments`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_id: currentUser.id,
                course_id: courseId,
                amount: price,
                payment_method: 'credit_card'
            })
        });

        const paymentResult = await paymentResponse.json();
        
        if (!paymentResponse.ok) {
            hideLoading();
            showToast(paymentResult.error || 'Pembayaran gagal', 'error');
            return;
        }

        // Create enrollment
        const enrollmentResponse = await fetch(`${API_BASE_URL}/enrollments`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                student_id: currentUser.id,
                course_id: courseId
            })
        });

        const enrollmentResult = await enrollmentResponse.json();
        hideLoading();

        if (enrollmentResponse.ok) {
            showToast('Berhasil mendaftar kursus!', 'success');
            loadMyCourses();
        } else {
            showToast(enrollmentResult.error || 'Pendaftaran gagal', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan', 'error');
        console.error('Enroll error:', error);
    }
}

async function loadMyCourses() {
    if (!currentUser || currentUser.role !== 'student') return;

    showLoading();
    try {
        const response = await fetch(`${API_BASE_URL}/enrollments?student_id=${currentUser.id}`);
        const result = await response.json();
        hideLoading();

        if (response.ok) {
            displayEnrollments(result.enrollments || []);
        } else {
            showToast('Gagal memuat kursus saya', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan', 'error');
        console.error('Load enrollments error:', error);
    }
}

function displayEnrollments(enrollments) {
    const grid = document.getElementById('enrollmentsGrid');
    const section = document.getElementById('my-courses');

    if (enrollments.length === 0) {
        grid.innerHTML = '<p style="text-align: center; grid-column: 1/-1; color: var(--text-secondary);">Anda belum terdaftar di kursus manapun.</p>';
        section.style.display = 'block';
        return;
    }

    grid.innerHTML = enrollments.map(enrollment => {
        const course = enrollment.course || {};
        const progress = enrollment.progress || 0;
        
        return `
            <div class="enrollment-card fade-in">
                <div class="enrollment-header">
                    <div>
                        <h3 class="course-title">${course.title || 'Unknown Course'}</h3>
                        <p style="color: var(--text-secondary); font-size: 0.875rem;">${course.category || 'Umum'} • ${course.level || 'beginner'}</p>
                    </div>
                    <span style="background: ${enrollment.status === 'active' ? 'var(--success-color)' : 'var(--text-secondary)'}; color: white; padding: 0.25rem 0.75rem; border-radius: 0.25rem; font-size: 0.75rem; text-transform: uppercase;">${enrollment.status}</span>
                </div>
                <p style="color: var(--text-secondary); margin-bottom: 0.5rem;">Progress: ${progress.toFixed(1)}%</p>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${progress}%"></div>
                </div>
            </div>
        `;
    }).join('');

    section.style.display = 'block';
}

function viewCourseDetails(courseId) {
    showToast('Fitur detail kursus akan segera hadir', 'success');
}

// Utility Functions
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.classList.add('show');
    document.body.style.overflow = 'hidden';
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.classList.remove('show');
    document.body.style.overflow = '';
}

function showLoading() {
    document.getElementById('loadingOverlay').classList.add('show');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.remove('show');
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function formatPrice(price) {
    return new Intl.NumberFormat('id-ID').format(price);
}

function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        section.scrollIntoView({ behavior: 'smooth' });
    }
}

function setupScrollAnimations() {
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, { threshold: 0.1 });

    document.querySelectorAll('.course-card, .feature-card, .enrollment-card').forEach(el => {
        observer.observe(el);
    });
}

// Navigation link handlers
document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        if (link.getAttribute('href').startsWith('#')) {
            e.preventDefault();
            const targetId = link.getAttribute('href').substring(1);
            scrollToSection(targetId);
            
            // Update active state
            document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        }
    });
});

// My Courses link handler
document.getElementById('myCoursesLink').addEventListener('click', (e) => {
    e.preventDefault();
    scrollToSection('my-courses');
    loadMyCourses();
});

// Account Settings Functions
function openSettingsModal() {
    if (!currentUser) {
        showToast('Silakan login terlebih dahulu', 'error');
        return;
    }
    
    // Load current user data
    document.getElementById('updateUsername').value = currentUser.username || '';
    document.getElementById('updateEmail').value = currentUser.email || '';
    document.getElementById('updateFullName').value = currentUser.full_name || '';
    document.getElementById('updateRole').value = currentUser.role || '';
    
    // Reset password field
    document.getElementById('updatePassword').value = '';
    
    // Reset to update tab
    switchTab('updateTab');
    
    openModal('settingsModal');
}

function switchTab(tabId) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active from all buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabId).classList.add('active');
    
    // Activate corresponding button
    const buttons = document.querySelectorAll('.tab-button');
    if (tabId === 'updateTab') {
        buttons[0].classList.add('active');
    } else if (tabId === 'deleteTab') {
        buttons[1].classList.add('active');
    }
}

async function handleUpdateProfile(e) {
    e.preventDefault();
    
    if (!currentUser) {
        showToast('Silakan login terlebih dahulu', 'error');
        return;
    }
    
    showLoading();
    
    const updateData = {
        email: document.getElementById('updateEmail').value,
        full_name: document.getElementById('updateFullName').value
    };
    
    // Only include password if provided
    const password = document.getElementById('updatePassword').value;
    if (password && password.trim() !== '') {
        updateData.password = password;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/users/${currentUser.id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(updateData)
        });
        
        const result = await response.json();
        hideLoading();
        
        if (response.ok) {
            // Update current user
            currentUser = result.user;
            localStorage.setItem('currentUser', JSON.stringify(currentUser));
            updateUI(); // This will also update the avatar
            showToast('Profil berhasil diperbarui!', 'success');
            closeModal('settingsModal');
        } else {
            showToast(result.error || 'Gagal memperbarui profil', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan. Pastikan semua service berjalan.', 'error');
        console.error('Update profile error:', error);
    }
}

async function handleDeleteAccount(e) {
    e.preventDefault();
    
    if (!currentUser) {
        showToast('Silakan login terlebih dahulu', 'error');
        return;
    }
    
    const confirmText = document.getElementById('deleteConfirm').value;
    
    if (confirmText !== 'HAPUS') {
        showToast('Konfirmasi tidak sesuai. Ketik "HAPUS" untuk konfirmasi.', 'error');
        return;
    }
    
    // Double confirmation
    if (!confirm('Apakah Anda benar-benar yakin ingin menghapus akun? Tindakan ini TIDAK DAPAT DIBATALKAN!')) {
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/users/${currentUser.id}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        hideLoading();
        
        if (response.ok) {
            showToast('Akun berhasil dihapus', 'success');
            closeModal('settingsModal');
            
            // Logout user
            handleLogout();
            
            // Redirect to home
            setTimeout(() => {
                scrollToSection('home');
            }, 1000);
        } else {
            showToast(result.error || 'Gagal menghapus akun', 'error');
        }
    } catch (error) {
        hideLoading();
        showToast('Terjadi kesalahan. Pastikan semua service berjalan.', 'error');
        console.error('Delete account error:', error);
    }
}

// ===== END OF APP.JS =====

