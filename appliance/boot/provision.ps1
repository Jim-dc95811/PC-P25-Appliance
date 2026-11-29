# Provision this box as a P25 appliance, in one pass:
#   [1] pin the power state (never sleep/blank, buttons do nothing, no USB nap,
#       no hibernate, no fast-startup) -- same settings proven on the tablet.
#   [2] install the autostart (Wi-Fi AP + full-screen display via our own host).
# Run elevated -- "Set up this box.bat" handles the admin prompt.
$ErrorActionPreference = "Continue"
$here = $PSScriptRoot; if (-not $here) { $here = (Get-Location).Path }

Write-Host "=================================================="
Write-Host "  P25 Appliance -- provisioning this box"
Write-Host "=================================================="
Write-Host ""
Write-Host "[1/2] Pinning the power state..."

$PB   = "4f971e89-eebd-4455-a8de-9e59040e7347"   # buttons subgroup
$PBTN = "7648efa3-dd9c-4e3e-b566-50f929386280"   # power button
$SBTN = "96996bc0-ad50-47ec-923b-6f41874dd9eb"   # sleep button
$USBG = "2a737441-1930-4402-8d77-b2bebba308a3"   # USB subgroup
$USBS = "48e6b7a6-50f5-4782-a5d4-53bb8f07e226"   # USB selective suspend

powercfg /change standby-timeout-ac 0
powercfg /change standby-timeout-dc 0
powercfg /change monitor-timeout-ac 0
powercfg /change monitor-timeout-dc 0
powercfg /hibernate off
powercfg /setacvalueindex SCHEME_CURRENT $USBG $USBS 0
powercfg /setdcvalueindex SCHEME_CURRENT $USBG $USBS 0
powercfg /setacvalueindex SCHEME_CURRENT $PB $PBTN 0
powercfg /setdcvalueindex SCHEME_CURRENT $PB $PBTN 0
powercfg /setacvalueindex SCHEME_CURRENT $PB $SBTN 0
powercfg /setdcvalueindex SCHEME_CURRENT $PB $SBTN 0
powercfg /setactive SCHEME_CURRENT
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /v HiberbootEnabled /t REG_DWORD /d 0 /f | Out-Null

Write-Host "      power pinned (a reboot makes the USB change fully take hold)."
Write-Host ""
Write-Host "[2/2] Installing the autostart (Wi-Fi AP + full-screen display)..."
Write-Host ""

$installer = Join-Path $here "install_autostart.ps1"
if (-not (Test-Path $installer)) { throw "install_autostart.ps1 not found next to provision.ps1" }
& $installer
