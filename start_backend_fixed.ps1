<#
.SYNOPSIS
    Robust backend startup script for Assistive AI Platform
    Handles: model paths, dependencies, Python detection, Redis fallback
#>

param(
    [switch]$SkipInstall,
    [switch]$NoAnaconda
)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Assistive AI Platform - Backend Startup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# --- 1. Detect Python ---
$pythonCmd = $null
$anacondaPath = "C:\Users\shasw\anaconda3\python.exe"

if (-not $NoAnaconda -and (Test-Path $anacondaPath)) {
    $pythonCmd = $anacondaPath
    Write-Host "Using Anaconda Python: $anacondaPath" -ForegroundColor Green
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = "python"
    Write-Host "Using system Python: $($pythonCmd)" -ForegroundColor Green
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCmd = "py"
    Write-Host "Using Python launcher: $($pythonCmd)" -ForegroundColor Green
} else {
    Write-Error "Python not found! Install Python 3.10+ or Anaconda"
    exit 1
}

# Verify Python version
$version = & $pythonCmd -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
Write-Host "  Python version: $version"
if ([version]$version -lt [version]"3.10") {
    Write-Warning "  Python 3.10+ recommended for AI packages"
}

# --- 2. Set working directory ---
$projectRoot = "C:\Users\shasw\assistive-ai-platform"
$backendDir = Join-Path $projectRoot "backend"
Set-Location $backendDir
Write-Host "  Working directory: $backendDir"

# --- 3. Verify .env exists ---
$envFile = Join-Path $backendDir ".env"
if (-not (Test-Path $envFile)) {
    Write-Error ".env file not found at $envFile"
    exit 1
}
Write-Host ".env file found" -ForegroundColor Green

# --- 4. Verify model exists ---
$modelPath = Join-Path $backendDir "app\models\yolov8n.onnx"
if (-not (Test-Path $modelPath)) {
    Write-Error "YOLO model not found at $modelPath"
    Write-Host "  Expected: backend/app/models/yolov8n.onnx"
    exit 1
}
Write-Host "YOLO model found: $modelPath" -ForegroundColor Green

# --- 5. Install dependencies ---
if (-not $SkipInstall) {
    Write-Host "`n[1/3] Installing Python dependencies..." -ForegroundColor Yellow
    try {
        & $pythonCmd -m pip install --upgrade pip -q
        & $pythonCmd -m pip install -r requirements.txt
        Write-Host "Dependencies installed" -ForegroundColor Green
    } catch {
        Write-Error "Failed to install dependencies: $_"
        exit 1
    }
} else {
    Write-Host "[1/3] Skipping dependency install (--SkipInstall)" -ForegroundColor Yellow
}

# --- 6. Check Redis (optional) ---
Write-Host "`n[2/3] Checking Redis..." -ForegroundColor Yellow
$redisAvailable = $false
try {
    $redisTest = & $pythonCmd -c "import redis; r=redis.Redis(host='localhost',port=6379,socket_connect_timeout=1); r.ping(); print('ok')" 2>$null
    if ($redisTest -eq "ok") {
        $redisAvailable = $true
        Write-Host "Redis available at localhost:6379" -ForegroundColor Green
    }
} catch { }
if (-not $redisAvailable) {
    Write-Host "Redis not running - using in-memory token fallback (OK for dev)" -ForegroundColor Yellow
    Write-Host "  To enable Redis: docker run -d -p 6379:6379 redis:alpine"
}

# --- 7. Start backend ---
Write-Host "`n[3/3] Starting backend on http://localhost:8000..." -ForegroundColor Yellow
Write-Host "  Swagger UI: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Health check: http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop" -ForegroundColor Gray
Write-Host "============================================" -ForegroundColor Cyan

# Use python -m uvicorn to avoid pip launcher issues
& $pythonCmd -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000