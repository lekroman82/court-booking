@echo off
chcp 65001 > nul
echo ============================================
echo   Установка голосового ввода (Whisper)
echo ============================================
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ОШИБКА] Python не найден!
    echo Установи Python с сайта: https://python.org
    echo Обязательно поставь галочку "Add Python to PATH"
    pause
    exit /b 1
)

echo [1/2] Обновление pip...
python -m pip install --upgrade pip

echo.
echo [2/2] Установка библиотек...
python -m pip install -r requirements.txt

echo.
echo ============================================
echo   Установка завершена!
echo   Теперь запусти: start_dictation.bat
echo ============================================
pause
