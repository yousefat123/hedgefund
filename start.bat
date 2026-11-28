@echo off
REM Hedge Fund Command Center: double-click to start. Opens http://127.0.0.1:8765
cd /d "%~dp0"
where py >nul 2>nul && (py app\server.py & goto :eof)
where python >nul 2>nul && (python app\server.py & goto :eof)
echo Python was not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then run this again.
pause
