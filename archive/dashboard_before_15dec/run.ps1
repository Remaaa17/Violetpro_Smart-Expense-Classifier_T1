# Smart Expense Classifier Dashboard - Run Script

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting Dashboard..." -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if node_modules exists
if (-not (Test-Path "node_modules")) {
    Write-Host "✗ Dependencies not installed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please run setup first:" -ForegroundColor Yellow
    Write-Host "  .\setup.ps1" -ForegroundColor Gray
    Write-Host ""
    exit 1
}

Write-Host "✓ Dependencies found" -ForegroundColor Green
Write-Host ""

# Check if backend is running
Write-Host "Checking backend API..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -TimeoutSec 2 -ErrorAction Stop
    Write-Host "✓ Backend API is running" -ForegroundColor Green
} catch {
    Write-Host "⚠ Backend API not detected" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please start the backend first:" -ForegroundColor Yellow
    Write-Host "  cd .." -ForegroundColor Gray
    Write-Host "  python -m uvicorn api.main:app --reload --port 8000" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Press Enter to continue anyway or Ctrl+C to exit..." -ForegroundColor Gray
    Read-Host
}

Write-Host ""
Write-Host "Starting development server..." -ForegroundColor Cyan
Write-Host "Dashboard will open at: http://localhost:3002" -ForegroundColor Green
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Gray
Write-Host ""

npm run dev
