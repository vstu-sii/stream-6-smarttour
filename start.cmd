@echo off
cd /d "%~dp0"
powershell -NoProfile -Command "try { if ((Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8766/health' -TimeoutSec 2).Content -eq 'ok') { exit 0 } } catch {}; exit 1"
if not errorlevel 1 (
    start "" "http://127.0.0.1:8766"
    exit /b 0
)
if exist "C:\Python314\python.exe" (
    "C:\Python314\python.exe" app.py
) else (
    py -3 app.py
)
pause
