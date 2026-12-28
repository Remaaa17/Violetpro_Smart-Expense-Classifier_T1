@echo off
rem Checks the phone app, then opens it in the browser at http://localhost:5050
setlocal
cd /d "%~dp0flutter_expense_app"
set "LOG=%~dp0run_app.log"
echo Started %date% %time% > "%LOG%"

where flutter >nul 2>&1
if errorlevel 1 (
  echo Flutter was not found. Install it or add it to PATH. >> "%LOG%"
  echo Flutter was not found. Install it or add it to PATH.
  pause
  exit /b 1
)

echo [1/3] Getting packages...
call flutter pub get >> "%LOG%" 2>&1

echo [2/3] Running the tests (see run_app.log)...
call flutter test >> "%LOG%" 2>&1
if errorlevel 1 (echo TESTS FAILED >> "%LOG%" & echo Some tests failed, see run_app.log. The app still opens.) else (echo TESTS PASSED >> "%LOG%")

rem Use Docker when it runs, it has the new /api/v1/ask. Otherwise the Space.
set "API=https://reemaieng-smart-expense-classifie-ai-intern.hf.space"
curl -s -o nul -w "%%{http_code}" http://localhost:8000/health > "%TEMP%\sec_health.txt" 2>nul
set /p CODE=<"%TEMP%\sec_health.txt"
if "%CODE%"=="200" set "API=http://localhost:8000"
echo Server: %API% >> "%LOG%"

echo [3/3] Starting the app. In about two minutes open http://localhost:5050  (server: %API%)
echo APP STARTING >> "%LOG%"
call flutter run -d web-server --web-port 5050 --release --dart-define=API=%API% >> "%LOG%" 2>&1
