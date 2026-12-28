@echo off
rem Builds and starts the project in Docker, then checks it. Retries when the internet drops.
setlocal
cd /d "%~dp0"
set "LOG=docker_update.log"
echo Started %date% %time% > "%LOG%"

echo [1/5] Checking Docker...
docker info >nul 2>&1
if not errorlevel 1 goto pull
echo       Opening Docker Desktop, please wait...
start "" "%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
set /a tries=0
:wait_docker
ping -n 6 127.0.0.1 >nul
docker info >nul 2>&1
if not errorlevel 1 goto pull
set /a tries+=1
if %tries% lss 60 goto wait_docker
set "MSG=Docker Desktop did not start"
goto failed

:pull
echo [2/5] Downloading Node...
set /a tries=0
:pull_again
set /a tries+=1
echo       Try %tries% of 20
docker pull node:22-slim
if not errorlevel 1 goto build
if %tries% lss 20 goto pull_again
set "MSG=Node download failed"
goto failed

:build
echo [3/5] Building the image. This can be slow and quiet, do not close the window.
set /a tries=0
:build_again
set /a tries+=1
echo       Try %tries% of 10
echo --- build try %tries% >> "%LOG%"
docker compose --progress plain build --pull >> "%LOG%" 2>&1
if not errorlevel 1 goto run
if %tries% lss 10 goto build_again
set "MSG=Build failed"
goto failed

:run
echo [4/5] Starting the project...
docker compose up -d >> "%LOG%" 2>&1
if errorlevel 1 (
    set "MSG=Start failed. If START_DEMO is open, close it and run this file again"
    goto failed
)
set /a tries=0
:wait_api
ping -n 4 127.0.0.1 >nul
curl -s -f http://localhost:8000/health >> "%LOG%" 2>&1
if not errorlevel 1 goto check
set /a tries+=1
if %tries% lss 30 goto wait_api
docker compose logs --tail 50 >> "%LOG%" 2>&1
set "MSG=The project started but does not answer"
goto failed

:check
echo. >> "%LOG%"
docker compose ps -a >> "%LOG%" 2>&1
echo [5/5] Testing...
python -m tests.check_live
if errorlevel 1 (
    set "MSG=It runs, but a test failed"
    goto failed
)
echo RESULT: OK >> "%LOG%"
echo.
echo DONE. Opening the dashboard...
start "" http://localhost:8000/dashboard/
pause
exit /b 0

:failed
echo RESULT: %MSG% >> "%LOG%"
echo.
echo STOPPED: %MSG%
echo Details are in %LOG%
pause
exit /b 1
