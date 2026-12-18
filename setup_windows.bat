@echo off
REM Ammu setup for Windows. Double-click once.
cd /d "%~dp0"
echo Installing Ammu's Python packages...
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo If pyaudio failed, run:  py -m pip install pipwin ^&^& py -m pipwin install pyaudio
)
echo.
echo Scheduling the morning briefing every day at 8:00 AM...
schtasks /Create /F /SC DAILY /ST 08:00 /TN "Ammu Morning Briefing" /TR "cmd /c cd /d \"%~dp0\" && py main.py briefing"
echo.
echo Making Ammu start automatically when you log in...
> "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Ammu.bat" echo @echo off
>> "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Ammu.bat" echo cd /d "%~dp0"
>> "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Ammu.bat" echo start "Ammu" py main.py
echo.
echo Done. Start Ammu now by double-clicking start_ammu.bat
pause
