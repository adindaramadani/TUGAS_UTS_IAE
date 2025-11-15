@echo off
echo ========================================
echo START API GATEWAY - FIXED VERSION
echo ========================================
echo.

echo [1] Killing processes on port 5000...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000 ^| findstr LISTENING') do (
    echo   Killing PID %%a...
    taskkill /PID %%a /F >nul 2>&1
)
timeout /t 2 /nobreak >nul

echo.
echo [2] Starting API Gateway (Simple Version)...
echo.
echo ========================================
echo API GATEWAY RUNNING
echo ========================================
echo.
echo JANGAN TUTUP WINDOW INI!
echo.
echo Health: http://localhost:5000/health
echo.
echo ========================================
echo.

python start_gateway_simple.py

pause

