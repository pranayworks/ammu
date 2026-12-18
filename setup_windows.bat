@echo off
REM Jarvis setup for Windows. Run once by double-clicking.
cd /d "%~dp0"
echo Installing Jarvis's Python packages...
py -m pip install -r requirements.txt || python -m pip install -r requirements.txt
echo.
echo Scheduling the morning briefing every day at 8:00 AM...
schtasks /Create /F /SC DAILY /ST 08:00 /TN "Jarvis Morning Briefing" /TR "cmd /c cd /d \"%~dp0\" && py jarvis.py"
echo.
echo Done. Test it now with:  py jarvis.py
pause
