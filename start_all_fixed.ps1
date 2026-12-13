<#
.SYNOPSIS
    Starts both backend and frontend in separate PowerShell windows
#>

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Assistive AI Platform - Full Stack Start" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

$projectRoot = "C:\Users\shasw\assistive-ai-platform"
$backendScript = Join-Path $projectRoot "start_backend_fixed.ps1"
$frontendScript = Join-Path $projectRoot "start_frontend_fixed.ps1"

if (-not (Test-Path $backendScript) -or -not (Test-Path $frontendScript)) {
    Write-Error "Startup scripts not found!"
    exit 1
}

# Start backend in new window
Write-Host "`nStarting backend in new window..." -ForegroundColor Yellow
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$backendScript`""

# Wait for backend to start
Write-Host "Waiting 5 seconds for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# Start frontend in new window
Write-Host "Starting frontend in new window..." -ForegroundColor Yellow
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$frontendScript`""

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  Both servers starting in separate windows" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Green
Write-Host "          http://localhost:8000/docs (Swagger)" -ForegroundColor Gray
Write-Host "          http://localhost:8000/health" -ForegroundColor Gray
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Green
Write-Host "`nTo stop: Close both PowerShell windows" -ForegroundColor Gray
Write-Host "`nFirst run downloads BLIP VLM model (~500MB) - may take 1-2 min" -ForegroundColor Yellow