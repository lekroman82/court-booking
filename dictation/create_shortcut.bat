@echo off
chcp 65001 > nul
echo Создание ярлыка на рабочем столе...

set SCRIPT_DIR=%~dp0
set SHORTCUT=%USERPROFILE%\Desktop\Голосовой ввод.lnk
set TARGET=%SCRIPT_DIR%start_dictation.bat

powershell -Command "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('%SHORTCUT%'); $s.TargetPath = '%TARGET%'; $s.WorkingDirectory = '%SCRIPT_DIR%'; $s.IconLocation = 'shell32.dll,168'; $s.Description = 'Голосовой ввод на русском'; $s.Save()"

echo Ярлык создан на рабочем столе: "Голосовой ввод"
pause
