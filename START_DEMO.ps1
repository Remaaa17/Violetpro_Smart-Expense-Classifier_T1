# Smart Expense Classifier - Demo Launcher
# Starts both backend and dashboard automatically

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Smart Expense Classifier with Voice  " -ForegroundColor Cyan
Write-Host "          Complete Demo Launcher        " -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/4] Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "  ✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    Write-Host "  Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "[2/4] Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "  ✓ Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found" -ForegroundColor Red
    Write-Host "  Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Red
    exit 1
}

# Check dashboard dependencies
Write-Host "[3/4] Checking dashboard setup..." -ForegroundColor Yellow
if (Test-Path "dashboard/node_modules") {
    Write-Host "  ✓ Dashboard dependencies installed" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Dashboard not set up yet" -ForegroundColor Yellow
    Write-Host "  Running setup..." -ForegroundColor Yellow
    cd dashboard
    npm install
    cd ..
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  ✗ Setup failed" -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Dashboard setup complete" -ForegroundColor Green
}

# Check models
Write-Host "[4/4] Checking ML models..." -ForegroundColor Yellow
if (Test-Path "models/universal_final/model.pkl") {
    Write-Host "  ✓ Models found" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Models not found in models/universal_final/" -ForegroundColor Yellow
    Write-Host "  Classification may fail. Train models first." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Starting Services..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

Write-Host "Starting Backend API (Port 8000)..." -ForegroundColor Cyan
Write-Host "Starting Dashboard (Port 3002)..." -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C in this window to stop BOTH services" -ForegroundColor Yellow
Write-Host ""

# Start backend in background
$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    python -m uvicorn api.main:app --reload --port 8000 2>&1 | ForEach-Object { 
        "[BACKEND] $_" 
    }
}

# Wait for backend to start
Write-Host "Waiting for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# Start dashboard in background
$dashboardJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    cd dashboard
    npm run dev 2>&1 | ForEach-Object { 
        "[DASHBOARD] $_" 
    }
}

# Wait for dashboard to start
Write-Host "Waiting for dashboard to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Services Running!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend API:  http://localhost:8000" -ForegroundColor White
Write-Host "API Docs:     http://localhost:8000/docs" -ForegroundColor White
Write-Host "Dashboard:    http://localhost:3002" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening dashboard in browser..." -ForegroundColor Gray
Start-Sleep -Seconds 2

# Open browser
Start-Process "http://localhost:3002"

Write-Host ""
Write-Host "Press Ctrl+C to stop all services and exit" -ForegroundColor Yellow
Write-Host ""

# Monitor jobs and show output
try {
    while ($true) {
        # Get backend output
        $backendOutput = Receive-Job -Job $backendJob -ErrorAction SilentlyContinue
        if ($backendOutput) {
            $backendOutput | ForEach-Object { Write-Host $_ -ForegroundColor Gray }
        }

        # Get dashboard output
        $dashboardOutput = Receive-Job -Job $dashboardJob -ErrorAction SilentlyContinue
        if ($dashboardOutput) {
            $dashboardOutput | ForEach-Object { Write-Host $_ -ForegroundColor DarkCyan }
        }

        # Check if jobs are still running
        if ($backendJob.State -ne 'Running' -or $dashboardJob.State -ne 'Running') {
            Write-Host ""
            Write-Host "⚠ A service has stopped unexpectedly" -ForegroundColor Yellow
            break
        }

        Start-Sleep -Milliseconds 500
    }
} finally {
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    Stop-Job -Job $backendJob -ErrorAction SilentlyContinue
    Stop-Job -Job $dashboardJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob -Force -ErrorAction SilentlyContinue
    Remove-Job -Job $dashboardJob -Force -ErrorAction SilentlyContinue
    Write-Host "✓ Services stopped" -ForegroundColor Green
    Write-Host ""
}
