<#
.SYNOPSIS
    Robust frontend startup script for Assistive AI Platform
#>

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Assistive AI Platform - Frontend Startup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# --- 1. Check Node.js ---
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js not found! Install from https://nodejs.org/ (v18+)"
    exit 1
}
$nodeVersion = node --version
Write-Host "Node.js: $nodeVersion" -ForegroundColor Green

if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "npm not found!"
    exit 1
}
Write-Host "npm: $(npm --version)" -ForegroundColor Green

# --- 2. Set working directory ---
$projectRoot = "C:\Users\shasw\assistive-ai-platform"
$frontendDir = Join-Path $projectRoot "frontend"
Set-Location $frontendDir
Write-Host "  Working directory: $frontendDir"

# --- 3. Install dependencies ---
Write-Host "`n[1/2] Installing Node.js dependencies..." -ForegroundColor Yellow
try {
    if (-not (Test-Path "node_modules")) {
        npm install
    } else {
        Write-Host "  node_modules exists, skipping install (delete to force reinstall)"
    }
    Write-Host "Dependencies ready" -ForegroundColor Green
} catch {
    Write-Error "Failed to install dependencies: $_"
    exit 1
}

# --- 4. Start frontend ---
Write-Host "`n[2/2] Starting frontend on http://localhost:3000..." -ForegroundColor Yellow
Write-Host "`nPress Ctrl+C to stop" -ForegroundColor Gray
Write-Host "============================================" -ForegroundColor Cyan

npm run dev