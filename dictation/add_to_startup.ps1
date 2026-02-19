$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$startupFolder = [Environment]::GetFolderPath("Startup")
$shortcutPath = "$startupFolder\Voice Dictation RU.lnk"
$targetPath = "$scriptDir\start_dictation.bat"

$ws = New-Object -ComObject WScript.Shell
$shortcut = $ws.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $targetPath
$shortcut.WorkingDirectory = $scriptDir
$shortcut.WindowStyle = 7
$shortcut.IconLocation = "shell32.dll,168"
$shortcut.Description = "Voice Dictation Russian (Whisper)"
$shortcut.Save()

Write-Host "OK! Added to startup: $shortcutPath" -ForegroundColor Green
