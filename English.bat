@echo off
rem Double-click: start the exercise page in the background and open it.
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 web\server.py & exit /b)
where pythonw >nul 2>nul && (start "" pythonw web\server.py & exit /b)
echo Python 3 was not found. Install it from https://www.python.org/downloads/ and start this file again.
pause
