Write-Host "=== Windows 11 Compatibility Check ===" -ForegroundColor Cyan

# CPU
$cpu = Get-WmiObject Win32_Processor
Write-Host "`n[CPU]"
Write-Host "  Name: $($cpu.Name)"
Write-Host "  Cores: $($cpu.NumberOfCores)"
Write-Host "  Speed: $($cpu.MaxClockSpeed) MHz"
if ($cpu.NumberOfCores -ge 2 -and $cpu.MaxClockSpeed -ge 1000) {
    Write-Host "  CPU: OK" -ForegroundColor Green
} else {
    Write-Host "  CPU: FAIL" -ForegroundColor Red
}

# RAM
$ramBytes = (Get-WmiObject Win32_ComputerSystem).TotalPhysicalMemory
$ramGB = [math]::Round($ramBytes / 1073741824, 1)
Write-Host "`n[RAM]"
Write-Host "  Total: $ramGB GB"
if ($ramGB -ge 4) {
    Write-Host "  RAM: OK" -ForegroundColor Green
} else {
    Write-Host "  RAM: FAIL (need 4GB+)" -ForegroundColor Red
}

# Storage (C: drive)
$disk = Get-WmiObject Win32_LogicalDisk | Where-Object { $_.DeviceID -eq "C:" }
$diskGB = [math]::Round($disk.Size / 1073741824, 1)
$freeGB = [math]::Round($disk.FreeSpace / 1073741824, 1)
Write-Host "`n[Storage C:]"
Write-Host "  Total: $diskGB GB  Free: $freeGB GB"
if ($diskGB -ge 64) {
    Write-Host "  Storage: OK" -ForegroundColor Green
} else {
    Write-Host "  Storage: FAIL (need 64GB+)" -ForegroundColor Red
}

# UEFI
$fwtype = (Get-ItemProperty "HKLM:\System\CurrentControlSet\Control" -Name PEFirmwareType -ErrorAction SilentlyContinue).PEFirmwareType
Write-Host "`n[UEFI / Firmware]"
if ($fwtype -eq 2) {
    Write-Host "  UEFI: YES - OK" -ForegroundColor Green
} elseif ($fwtype -eq 1) {
    Write-Host "  UEFI: NO (Legacy BIOS) - FAIL" -ForegroundColor Red
} else {
    Write-Host "  UEFI: Unknown" -ForegroundColor Yellow
}

# Secure Boot
$sbState = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\SecureBoot\State" -Name UEFISecureBootEnabled -ErrorAction SilentlyContinue).UEFISecureBootEnabled
Write-Host "`n[Secure Boot]"
if ($sbState -eq 1) {
    Write-Host "  Secure Boot: ENABLED - OK" -ForegroundColor Green
} elseif ($sbState -eq 0) {
    Write-Host "  Secure Boot: DISABLED - can be enabled in BIOS" -ForegroundColor Yellow
} else {
    Write-Host "  Secure Boot: Unknown" -ForegroundColor Yellow
}

# TPM
Write-Host "`n[TPM]"
try {
    $tpm = Get-WmiObject -Namespace "root\cimv2\security\microsofttpm" -Class "Win32_Tpm" -ErrorAction Stop
    if ($tpm) {
        Write-Host "  TPM Found. Spec: $($tpm.SpecVersion)" -ForegroundColor Green
        if ($tpm.SpecVersion -like "2.0*") {
            Write-Host "  TPM 2.0: OK" -ForegroundColor Green
        } else {
            Write-Host "  TPM version: $($tpm.SpecVersion) - need 2.0" -ForegroundColor Yellow
        }
    }
} catch {
    # Try registry fallback
    $tpmReg = Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Services\TPM" -ErrorAction SilentlyContinue
    if ($tpmReg) {
        Write-Host "  TPM service found in registry" -ForegroundColor Yellow
    } else {
        Write-Host "  TPM: Not detected (may be disabled in BIOS)" -ForegroundColor Red
    }
}

# DirectX
Write-Host "`n[DirectX]"
$dxdiag = Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\DirectX" -ErrorAction SilentlyContinue
if ($dxdiag) {
    Write-Host "  DirectX Version: $($dxdiag.Version)" -ForegroundColor Green
} else {
    Write-Host "  DirectX: Unknown" -ForegroundColor Yellow
}

# GPU
Write-Host "`n[GPU]"
Get-WmiObject Win32_VideoController | Select-Object Name, DriverVersion | ForEach-Object {
    Write-Host "  $($_.Name) | Driver: $($_.DriverVersion)"
}

Write-Host "`n=== Summary ===" -ForegroundColor Cyan
Write-Host "Model info:"
Get-WmiObject Win32_ComputerSystem | Select-Object Manufacturer, Model | ForEach-Object {
    Write-Host "  $($_.Manufacturer) $($_.Model)"
}
