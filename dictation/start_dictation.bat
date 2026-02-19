@echo off
echo ============================================
echo   Voice Dictation RU (Whisper)
echo   Hotkey: CTRL+F9  - start/stop recording
echo ============================================
echo.
cd /d "%~dp0"
"C:\Users\lekro\AppData\Local\Python\pythoncore-3.14-64\python.exe" -u "%~dp0dictation.py"
echo.
pause
