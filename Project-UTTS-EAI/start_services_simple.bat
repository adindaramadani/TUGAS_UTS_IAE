@echo off
echo ========================================
echo EDUPLATFORM - Starting Services (Simple)
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python tidak ditemukan!
    echo Pastikan Python sudah terinstall dan ada di PATH.
    pause
    exit /b 1
)

REM Check .env
if not exist .env (
    echo [INFO] Membuat file .env dari env.example...
    copy env.example .env >nul
    echo File .env telah dibuat.
    echo Silakan edit .env dengan konfigurasi MySQL Anda!
    echo.
    pause
)

REM Setup database
echo [1/3] Setting up databases...
python setup_database.py
if errorlevel 1 (
    echo [WARNING] Setup database gagal, tapi lanjutkan...
    echo.
)

REM Install dependencies
echo [2/3] Installing dependencies...
pip install -q -r requirements.txt
echo.

REM Start services
echo [3/3] Starting services...
echo.
echo Services akan dibuka di window terpisah.
echo JANGAN TUTUP window-window tersebut!
echo.
echo Tunggu 5 detik untuk services start...
timeout /t 5 /nobreak >nul

REM Start services in separate windows
start "User Service (5001)" cmd /k "cd /d %~dp0 && python services/user_service/app.py"
timeout /t 2 /nobreak >nul

start "Course Service (5002)" cmd /k "cd /d %~dp0 && python services/course_service/app.py"
timeout /t 2 /nobreak >nul

start "Enrollment Service (5003)" cmd /k "cd /d %~dp0 && python services/enrollment_service/app.py"
timeout /t 2 /nobreak >nul

start "Payment Service (5004)" cmd /k "cd /d %~dp0 && python services/payment_service/app.py"
timeout /t 2 /nobreak >nul

start "API Gateway (5000)" cmd /k "cd /d %~dp0 && python api_gateway/app.py"
timeout /t 3 /nobreak >nul

echo.
echo ========================================
echo Services telah dimulai di window terpisah!
echo ========================================
echo.
echo Tunggu beberapa detik untuk services initialize...
timeout /t 5 /nobreak >nul

echo.
echo Testing services...
python test_connection.py

echo.
echo ========================================
echo Jika ada service yang tidak berjalan:
echo 1. Lihat window service tersebut untuk error detail
echo 2. Pastikan MySQL sudah running
echo 3. Pastikan database sudah dibuat
echo 4. Check file .env untuk konfigurasi
echo ========================================
echo.
pause

