@echo off
title Assistive AI - Pre-Flight Check
echo ==========================================
echo ASSISTIVE AI PLATFORM - PRE-FLIGHT CHECK
echo ==========================================
echo.

REM Check 1: Backend directory exists
echo [1/6] Checking project structure...
if exist "backend\app\main.py" (
    echo    ✓ Backend found
) else (
    echo    ✗ BACKEND NOT FOUND - Run from project root!
    pause
    exit /b 1
)

if exist "frontend\package.json" (
    echo    ✓ Frontend found
) else (
    echo    ✗ FRONTEND NOT FOUND
    pause
    exit /b 1
)

REM Check 2: Python availability
echo.
echo [2/6] Checking Python...
where python >nul 2>&1
if %errorlevel% equ 0 (
    python --version
    echo    ✓ Python available
) else (
    echo    ✗ Python not in PATH
    echo    Trying Anaconda...
    if exist "%USERPROFILE%\anaconda3\python.exe" (
        echo    ✓ Anaconda found at %USERPROFILE%\anaconda3\python.exe
    ) else if exist "%USERPROFILE%\miniconda3\python.exe" (
        echo    ✓ Miniconda found at %USERPROFILE%\miniconda3\python.exe
    ) else (
        echo    ✗ No Python found - Install Python 3.10+ or Anaconda
        pause
        exit /b 1
    )
)

REM Check 3: Node.js availability
echo.
echo [3/6] Checking Node.js...
where node >nul 2>&1
if %errorlevel% equ 0 (
    node --version
    echo    ✓ Node.js available
) else (
    echo    ✗ Node.js not in PATH - Install from nodejs.org
    pause
    exit /b 1
)

REM Check 4: Backend dependencies
echo.
echo [4/6] Checking backend dependencies...
cd backend
if exist "requirements.txt" (
    echo    ✓ requirements.txt found
    echo    Checking key packages...
    python -c "import fastapi, uvicorn, onnxruntime, torch, transformers, easyocr, redis, pyttsx3, pydantic, jose, passlib, prometheus_client, cv2, numpy, Levenshtein" 2>nul
    if %errorlevel% equ 0 (
        echo    ✓ All key packages importable
    ) else (
        echo    ⚠ Some packages missing - will install on startup
    )
) else (
    echo    ✗ requirements.txt not found
)
cd ..

REM Check 5: Frontend dependencies
echo.
echo [5/6] Checking frontend dependencies...
cd frontend
if exist "node_modules" (
    echo    ✓ node_modules exists
) else (
    echo    ⚠ node_modules missing - will install on startup (first run slower)
)
if exist "package-lock.json" (
    echo    ✓ package-lock.json found
)
cd ..

REM Check 6: Model files
echo.
echo [6/6] Checking model files...
if exist "backend\app\models\yolov8n.onnx" (
    echo    ✓ YOLOv8n ONNX model found
) else (
    echo    ⚠ YOLOv8n ONNX not found - will download on first run
)

if exist "backend\app\models\yolov8n.pt" (
    echo    ✓ YOLOv8n PyTorch model found
)

echo.
echo ==========================================
echo PRE-FLIGHT COMPLETE
echo ==========================================
echo.
echo Next steps:
echo 1. Double-click start_all.bat to launch
echo 2. Open http://localhost:3000
echo 3. Click "Start Application"
echo 4. Allow camera + microphone permissions
echo.
echo Demo objects to have ready:
echo   - Coffee mug / cup (object detection)
echo   - Phone or book with text (OCR)
echo   - Printed sign: EXIT, STOP, CAUTION (OCR)
echo   - Your hand (emergency alert demo)
echo.
echo Backup video: demo_backup_*.mp4 (if live demo fails)
echo.
pause