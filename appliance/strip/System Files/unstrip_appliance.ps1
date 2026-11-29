# Undo "Strip for appliance": restore every service the strip disabled to its
# exact prior start type, from %LOCALAPPDATA%\P25Appliance\strip_backup.csv.
# Run as administrator.
$ErrorActionPreference = "SilentlyContinue"

$backup = Join-Path $env:LOCALAPPDATA "P25Appliance\strip_backup.csv"
if (-not (Test-Path $backup)) {
  Write-Host "No strip_backup.csv found in %LOCALAPPDATA%\P25Appliance -- nothing to undo."
  return
}

$map = @{ "Auto" = "Automatic"; "Automatic" = "Automatic"; "Manual" = "Manual"; "Disabled" = "Disabled" }

Write-Host "Restoring stripped services ..."
Write-Host ""
Import-Csv $backup | ForEach-Object {
  $t = $map[$_.PrevStartMode]
  if (-not $t) { $t = "Manual" }
  Set-Service -Name $_.Name -StartupType $t -ErrorAction SilentlyContinue
  if ($t -eq "Automatic") { Start-Service -Name $_.Name -ErrorAction SilentlyContinue }
  Write-Host ("  - {0}: restored to {1}" -f $_.Name, $t)
}
Write-Host ""
Write-Host "Restored. Re-enable Phone Link / Widgets / Terminal in Task Manager Startup if you want them back."
