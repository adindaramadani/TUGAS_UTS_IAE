@echo off
echo ========================================
echo EDUPLATFORM - Starting Services
echo ========================================
echo.

REM Check if .env exists
if not exist .env (
    echo [WARNING] File .env tidak ditemukan!
    echo Silakan copy env.example ke .env dan konfigurasi sesuai kebutuhan.
    echo.
    copy env.example .env
    echo File .env telah dibuat dari env.example
    echo Silakan edit .env dengan konfigurasi MySQL Anda!
    echo.
    pause
    exit /b 1
)

REM Setup database
echo [1/3] Setting up databases...
python setup_database.py
if errorlevel 1 (
    echo [ERROR] Setup database gagal!
    echo Pastikan MySQL sudah running dan konfigurasi di .env sudah benar.
    pause
    exit /b 1
)
echo.

REM Install dependencies if needed
echo [2/3] Checking dependencies...
pip install -q -r requirements.txt
if errorlevel 1 (
    echo [WARNING] Ada masalah saat install dependencies
    echo Coba jalankan: pip install -r requirements.txt
    echo.
)
echo.

REM Run services
echo [3/3] Starting all services...
echo.
echo Services akan dibuka di window terpisah.
echo JANGAN TUTUP window-window tersebut!
echo.
pause

REM Start each service in separate window
start "User Service" cmd /k "python services/user_service/app.py"
timeout /t 2 /nobreak >nul

start "Course Service" cmd /k "python services/course_service/app.py"
timeout /t 2 /nobreak >nul

start "Enrollment Service" cmd /k "python services/enrollment_service/app.py"
timeout /t 2 /nobreak >nul

start "Payment Service" cmd /k "python services/payment_service/app.py"
timeout /t 2 /nobreak >nul

echo.
echo Starting API Gateway (port 5000)...
start "API Gateway (5000)" cmd /k "cd /d %~dp0 && python api_gateway/app.py"
timeout /t 5 /nobreak >nul

REM Test API Gateway
echo.
echo Testing API Gateway connection...
python -c "import requests, time; time.sleep(2); r=requests.get('http://localhost:5000/health', timeout=3); print('OK' if r.status_code==200 else 'ERROR')" 2>nul
if errorlevel 1 (
    echo [WARNING] API Gateway mungkin belum ready atau ada error
    echo Check window "API Gateway (5000)" untuk melihat error message
)

echo.
echo ========================================
echo Semua services telah dimulai!
echo ========================================
echo.
echo Services berjalan di window terpisah.
echo.
echo Test koneksi dengan:
echo   python test_connection.py
echo.
echo Atau buka browser:
echo   http://localhost:5000/health
echo.
echo Tekan tombol apapun untuk test koneksi...
pause >nul

python test_connection.py

echo.
echo ========================================
echo Jika semua services OK, jalankan frontend:
echo   python serve_frontend.py
echo ========================================
echo.
pause

