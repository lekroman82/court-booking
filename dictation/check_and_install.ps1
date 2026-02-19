Write-Host "=== Проверка Python ===" -ForegroundColor Cyan

$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    Write-Host "Python найден: $($python.Source)" -ForegroundColor Green
    & python --version
} else {
    Write-Host "Python не найден в PATH." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Установка библиотек ===" -ForegroundColor Cyan
Write-Host "Это займет несколько минут (скачает ~500 MB)..." -ForegroundColor Yellow
Write-Host ""

$requirementsPath = "$PSScriptRoot\requirements.txt"

Write-Host "[1/2] Обновление pip..."
& python -m pip install --upgrade pip

Write-Host ""
Write-Host "[2/2] Установка библиотек для голосового ввода..."
& python -m pip install -r $requirementsPath

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "=== Всё установлено! ===" -ForegroundColor Green
    Write-Host "Запускаю голосовой ввод..." -ForegroundColor Cyan
    Write-Host ""
    & python "$PSScriptRoot\dictation.py"
} else {
    Write-Host "Ошибка при установке библиотек." -ForegroundColor Red
}
