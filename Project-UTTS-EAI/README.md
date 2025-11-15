# 🎓 EduPlatform - Online Learning Platform

Platform pembelajaran online yang dibangun dengan arsitektur **Microservice** menggunakan Python Flask. Setiap service memiliki database sendiri dan berkomunikasi melalui API Gateway.

## 📋 Fitur

- **4 Microservices** dengan database terpisah
- **API Gateway** untuk routing dan komunikasi antar service
- **Frontend Modern** dengan animasi dan UI yang minimalis
- **User Management** - Registrasi, Login, dan manajemen user
- **Enrollment System** - Pendaftaran siswa ke kursus

## Arsitektur

```
┌─────────────┐
│   Frontend  │
│  (HTML/CSS) │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ API Gateway │
│   (Port 5000)│
└──────┬──────┘
       │
       ├──► User Service (Port 5001) ──► user_service_db
       ├──► Course Service (Port 5002) ──► course_service_db
       ├──► Enrollment Service (Port 5003) ──► enrollment_service_db
       └──► Payment Service (Port 5004) ──► payment_service_db
```

## Quick Start

### Prerequisites

- Python 3.8+
- MySQL Server
- pip (Python package manager)

### Installation

1. **Clone atau download project ini**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables**
   ```bash
   # Copy file .env.example ke .env
   # Edit .env sesuai konfigurasi MySQL Anda
   ```

4. **Setup database**
   ```bash
   python setup_database.py
   ```

5. **Jalankan semua services**
   
   **Windows:**
   ```bash
   start.bat
   ```
   
   **Linux/Mac:**
   ```bash
   chmod +x start.sh
   ./start.sh
   ```
   
   **Atau manual:**
   ```bash
   python run_services.py
   ```

6. **Buka Frontend**
   
   **Cara 1: Menggunakan script (Recommended)**
   ```bash
   python serve_frontend.py
   ```
   Script ini akan otomatis membuka browser di `http://localhost:8000`
   
   **Cara 2: Manual**
   - Buka file `frontend/index.html` di browser
   - Atau serve dengan web server: `python -m http.server 8000 -d frontend`

7. **Test Koneksi (Optional)**
   ```bash
   python test_connection.py
   ```

8. **Tambahkan Sample Data (Optional)**
   ```bash
   python seed_data.py
   ```
   Script ini akan membuat sample users (instructors & students) dan courses untuk testing.

## Struktur Project

```
EDUPLATFORM/
│
├── api_gateway/          # API Gateway service
│   └── app.py
│
├── services/             # Microservices
│   ├── user_service/
│   │   └── app.py
│   ├── course_service/
│   │   └── app.py
│   ├── enrollment_service/
│   │   └── app.py
│   └── payment_service/
│       └── app.py
│
├── frontend/             # Frontend application
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── config.py             # Konfigurasi global
├── setup_database.py     # Script setup database
├── run_services.py        # Script run semua services
├── requirements.txt      # Python dependencies
├── .env.example          # Contoh file environment
├── start.bat             # Script start (Windows)
├── start.sh              # Script start (Linux/Mac)
└── README.md             # Dokumentasi
```

## 🔧 Konfigurasi

Edit file `.env` untuk mengkonfigurasi:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=

# Service Ports
USER_SERVICE_PORT=5001
COURSE_SERVICE_PORT=5002
ENROLLMENT_SERVICE_PORT=5003
PAYMENT_SERVICE_PORT=5004
API_GATEWAY_PORT=5000

# Database Names
USER_DB_NAME=user_service_db
COURSE_DB_NAME=course_service_db
ENROLLMENT_DB_NAME=enrollment_service_db
PAYMENT_DB_NAME=payment_service_db

# JWT Secret (ubah di production!)
JWT_SECRET_KEY=your-secret-key-change-in-production
```

## 📡 API Endpoints

### User Service
- `POST /api/users/register` - Registrasi user baru
- `POST /api/users/login` - Login user
- `GET /api/users` - Get semua users
- `GET /api/users/{id}` - Get user by ID
- `PUT /api/users/{id}` - Update user

### Course Service
- `GET /api/courses` - Get semua courses (dengan filter)
- `POST /api/courses` - Create course baru
- `GET /api/courses/{id}` - Get course by ID
- `PUT /api/courses/{id}` - Update course
- `DELETE /api/courses/{id}` - Delete course

### Enrollment Service
- `GET /api/enrollments` - Get semua enrollments (dengan filter)
- `POST /api/enrollments` - Create enrollment baru
- `GET /api/enrollments/{id}` - Get enrollment by ID
- `PUT /api/enrollments/{id}` - Update enrollment
- `DELETE /api/enrollments/{id}` - Delete enrollment


### Health Check
- `GET /health` - Check health semua services

## 🎨 Frontend Features

- ✨ **Modern UI** dengan animasi smooth
- 📱 **Responsive Design** untuk mobile dan desktop
- 🎭 **Animasi** gradient, fade-in, slide-up
- 🔐 **Authentication** dengan modal login/register
- 📚 **Course Management** dengan filter dan search
- 📊 **Progress Tracking** untuk enrolled courses

## 🧪 Testing

### Test Koneksi Services
```bash
python test_connection.py
```

### Manual API Testing

1. **Health Check:**
   ```bash
   curl http://localhost:5000/health
   ```

2. **Register User:**
   ```bash
   curl -X POST http://localhost:5000/api/users/register \
     -H "Content-Type: application/json" \
     -d '{"username":"testuser","email":"test@example.com","password":"test123","full_name":"Test User","role":"student"}'
   ```

3. **Get Courses:**
   ```bash
   curl http://localhost:5000/api/courses
   ```

### Test dari Frontend
1. Buka frontend di browser
2. Klik "Daftar" untuk membuat akun baru
3. Login dengan akun yang baru dibuat
4. Jelajahi kursus dan coba daftar ke kursus

## 🔍 Troubleshooting

### Service tidak bisa connect ke database
- Pastikan MySQL sudah berjalan
- Check konfigurasi di `.env`
- Pastikan database sudah dibuat dengan `setup_database.py`

### Port sudah digunakan
- Ubah port di file `.env`
- Atau stop service yang menggunakan port tersebut

### Frontend tidak bisa connect ke API
- Pastikan API Gateway berjalan di port 5000
- Check CORS settings
- Pastikan semua services sudah running

## 📝 Catatan

- Untuk production, ubah `JWT_SECRET_KEY` dengan key yang aman
- Setup proper authentication dan authorization
- Gunakan HTTPS untuk production
- Setup proper error handling dan logging
- Consider menggunakan message queue untuk async communication

## 👨‍💻 Development

### Menjalankan service secara individual:

```bash
# User Service
python services/user_service/app.py

# Course Service
python services/course_service/app.py

# Enrollment Service
python services/enrollment_service/app.py

# Payment Service
python services/payment_service/app.py

# API Gateway
python api_gateway/app.py
```

