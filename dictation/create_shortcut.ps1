$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = "$desktop\Voice Dictation RU.lnk"
$targetPath = "$scriptDir\start_dictation.bat"

$ws = New-Object -ComObject WScript.Shell
$shortcut = $ws.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetPath
$shortcut.WorkingDirectory = $scriptDir
$shortcut.IconLocation = "shell32.dll,168"
$shortcut.Description = "Voice Dictation Russian (Whisper)"
$shortcut.Save()

Write-Host "Ярлык создан на рабочем столе!" -ForegroundColor Green
Write-Host "Файл: $shortcutPath"
