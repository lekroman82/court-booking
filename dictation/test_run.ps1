Set-Location "$PSScriptRoot"
try {
    python dictation.py
} catch {
    Write-Host "EXCEPTION: $_" -ForegroundColor Red
    Read-Host "Press Enter to close"
}
