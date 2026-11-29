# Provision this box as a P25 appliance, in one pass:
#   [1] pin the power state (never sleep/blank, buttons do nothing, no USB nap,
#       no hibernate, no fast-startup) -- same settings proven on the tablet.
#   [2] install the decoder's Python packages (so it can actually decode).
#   [3] install the autostart (Wi-Fi AP + full-screen display via our own host).
#   then verify auto-login -- without it the box boots to a lock screen and
#   nothing starts, so we check and warn LOUD rather than silently omit it.
# Run elevated -- "Set up this box.bat" handles the admin prompt.
$ErrorActionPreference = "Continue"
$here = $PSScriptRoot; if (-not $here) { $here = (Get-Location).Path }

Write-Host "=================================================="
Write-Host "  P25 Appliance -- provisioning this box"
Write-Host "=================================================="
Write-Host ""
Write-Host "[1/4] Pinning the power state..."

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
Write-Host "[2/4] Installing the decoder's Python packages (needs internet, one time)..."
Write-Host "      numpy, scipy, sounddevice, pyserial"
if (Get-Command py -ErrorAction SilentlyContinue) {
  & py -3 -m pip install --upgrade numpy scipy sounddevice pyserial
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
  & python -m pip install --upgrade numpy scipy sounddevice pyserial
} else {
  Write-Host "      WARNING: Python not found on PATH. Install Python 3 and re-run --"
  Write-Host "      without numpy/scipy/sounddevice/pyserial the box shows a map but"
  Write-Host "      decodes NOTHING."
}
if ($LASTEXITCODE -ne 0) {
  Write-Host "      NOTE: pip reported a problem (check the internet connection)."
  Write-Host "      The decoder needs these four packages to work."
}
Write-Host ""
Write-Host "[3/4] Setting this box's Wi-Fi identity (unique SSID + random key)..."
$appdir = Join-Path $env:LOCALAPPDATA "P25Appliance"
New-Item -ItemType Directory -Force -Path $appdir | Out-Null
$wifiFile = Join-Path $appdir "wifi.txt"
$boxSsid = $null; $boxPass = $null
if (Test-Path $wifiFile) {
  foreach ($line in (Get-Content $wifiFile)) {
    if ($line -match '^\s*SSID\s*=\s*(.+?)\s*$') { $boxSsid = $Matches[1] }
    if ($line -match '^\s*PASS\s*=\s*(.+?)\s*$') { $boxPass = $Matches[1] }
  }
}
if ($boxSsid -and $boxPass) {
  Write-Host "      keeping this box's existing key (so already-paired phones still join)."
} else {
  $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  function Rand-Int($max) {
    $b = New-Object byte[] 4
    $rng.GetBytes($b)
    return [int]([System.BitConverter]::ToUInt32($b,0) % [uint32]$max)
  }
  $hex = New-Object byte[] 2
  $rng.GetBytes($hex)
  $boxSsid = "P25-MAP-{0:X2}{1:X2}" -f $hex[0], $hex[1]
  # Readable, sayable word list (4-7 letters, no ambiguous characters).
  $words = @(
    'amber','ridge','cedar','maple','river','stone','birch','delta','meadow','canyon',
    'summit','willow','cobalt','copper','bronze','silver','indigo','violet','auburn','ivory',
    'slate','onyx','jade','pearl','topaz','maroon','azure','crimson','scarlet','harbor',
    'falcon','forest','valley','marsh','reef','island','lagoon','pebble','grove','hollow',
    'ember','cinder','frost','breeze','comet','meteor','nebula','cosmos','planet','aurora',
    'zenith','otter','badger','beaver','bison','moose','heron','osprey','raven','finch',
    'robin','eagle','lynx','cougar','marten','ferret','weasel','bobcat','coyote','gopher',
    'marmot','pelican','puffin','walrus','dolphin','marlin','salmon','trout','perch','pike',
    'clover','thistle','laurel','sedge','aspen','poplar','hickory','walnut','hazel','rowan',
    'alder','juniper','cypress','redwood','dogwood','tundra','glacier','boulder','thunder','pewter',
    'quartz','basalt','marble','crystal','granite','lantern','beacon','anchor','compass','rudder')
  $w = @()
  while ($w.Count -lt 3) {
    $c = $words[(Rand-Int $words.Count)]
    if ($w -notcontains $c) { $w += $c }
  }
  $num = 10 + (Rand-Int 90)
  $boxPass = ($w -join '-') + '-' + $num
  Set-Content -Path $wifiFile -Encoding Ascii -Value @("SSID=$boxSsid", "PASS=$boxPass")
  $rng.Dispose()
  Write-Host "      generated a new per-box key (saved in wifi.txt)."
}
Write-Host ""
Write-Host "[4/4] Installing the autostart (Wi-Fi AP + full-screen display)..."
Write-Host ""

$installer = Join-Path $here "install_autostart.ps1"
if (-not (Test-Path $installer)) { throw "install_autostart.ps1 not found next to provision.ps1" }
& $installer

# ---- verify auto-login (the whole hands-off premise depends on it) ----
Write-Host ""
Write-Host "Checking auto-login..."
$wl = "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon"
$aal = (Get-ItemProperty -Path $wl -Name AutoAdminLogon -ErrorAction SilentlyContinue).AutoAdminLogon
if ($aal -eq "1") {
  Write-Host "  Auto-login is ON -- power-on will reach the desktop by itself. Good."
} else {
  Write-Host ""
  Write-Host "  ============================================================"
  Write-Host "   WARNING: AUTO-LOGIN IS NOT SET on this box."
  Write-Host ""
  Write-Host "   Without it, this box boots to the Windows LOCK SCREEN and"
  Write-Host "   NOTHING starts -- no hotspot, no map -- and no one in the"
  Write-Host "   field can type a password. It is NOT hands-off until you"
  Write-Host "   set this ONE time:"
  Write-Host ""
  Write-Host "     1. Settings > Accounts > Sign-in options > turn OFF"
  Write-Host "        'require Windows Hello sign-in for Microsoft accounts'."
  Write-Host "     2. Win+R, run  netplwiz , uncheck 'Users must enter a user"
  Write-Host "        name and password', enter this account's password."
  Write-Host "     3. Reboot and confirm it reaches the desktop on its own."
  Write-Host "  ============================================================"
}

# ---- show this box's Wi-Fi (the last thing on screen, so it's easy to copy) ----
Write-Host ""
Write-Host "  ************************************************************"
Write-Host "   THIS BOX'S WI-FI   (unique to this box -- write it on the box)"
Write-Host ""
Write-Host ("     Network  :  " + $boxSsid)
Write-Host ("     Password :  " + $boxPass)
Write-Host ""
Write-Host "   A phone joins that network, then opens  http://192.168.137.1:8080"
Write-Host ("   Also saved in:  " + $wifiFile)
Write-Host "   (This is the real per-box key -- it is NOT in the public repo.)"
Write-Host "  ************************************************************"
