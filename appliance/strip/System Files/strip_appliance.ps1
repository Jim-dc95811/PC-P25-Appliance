# Strip a DEDICATED P25 appliance box: disable update / telemetry / Bluetooth /
# bloat SERVICES only -- safe and fully reversible. Records each service's prior
# start type to %LOCALAPPDATA%\P25Appliance\strip_backup.csv so "Undo the strip"
# restores it exactly.
#
# Deliberately does NOT touch:
#   - Windows Update core (wuauserv / UsoSvc) -- the airgap is our freeze, and
#     fighting Windows Update with disabled services is invasive and Windows
#     re-enables it anyway.
#   - Intel graphics / USB / audio drivers, or anything the receiver needs.
# Run as administrator.
$ErrorActionPreference = "SilentlyContinue"

$targets = @(
  "edgeupdate","edgeupdatem",      # Microsoft Edge auto-update (we use our own WebView2 host; frozen)
  "DoSvc",                          # Delivery Optimization (peer update cache)
  "DiagTrack",                      # Connected User Experiences and Telemetry
  "dmwappushservice",               # WAP push message routing
  "DSAService","DSAUpdateService",  # Intel Driver & Support Assistant (auto-updater)
  "bthserv","BTAGService",          # Bluetooth (a radio we do not use in the field)
  "Fax",
  "MapsBroker"                      # Downloaded Maps Manager
)

$dir = Join-Path $env:LOCALAPPDATA "P25Appliance"
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$backup = Join-Path $dir "strip_backup.csv"
$rows = @()

Write-Host "Stripping appliance services (reversible) ..."
Write-Host ""
foreach ($name in $targets) {
  $svc = Get-Service -Name $name -ErrorAction SilentlyContinue
  if (-not $svc) { Write-Host ("  - {0}: not present, skipped" -f $name); continue }
  $cim = Get-CimInstance Win32_Service -Filter ("Name='{0}'" -f $name)
  $cur = if ($cim) { $cim.StartMode } else { "Manual" }   # Auto / Manual / Disabled
  $rows += [pscustomobject]@{ Name = $name; PrevStartMode = $cur }
  Stop-Service -Name $name -Force -ErrorAction SilentlyContinue
  Set-Service  -Name $name -StartupType Disabled -ErrorAction SilentlyContinue
  Write-Host ("  - {0}: was {1} -> Disabled + stopped" -f $name, $cur)
}

if ($rows.Count) {
  $rows | Export-Csv -NoTypeInformation -Path $backup
  Write-Host ""
  Write-Host ("Saved restore list: {0}" -f $backup)
}
Write-Host ""
Write-Host "Done. Reboot to fully settle. 'Undo the strip.bat' restores every service above."
Write-Host ""
Write-Host "Also do this by hand (1 click each, not scriptable safely):"
Write-Host "  Task Manager -> Startup apps -> disable Phone Link, Widgets, Terminal."
Write-Host "  If MY POSITION ever goes blank: Device Manager -> disable the built-in GPS/location sensor (you use the Garmin USB)."
