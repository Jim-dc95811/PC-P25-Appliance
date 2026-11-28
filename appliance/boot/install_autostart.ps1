# Install the appliance autostart: two scheduled tasks that fire at logon so the
# box comes up on its own -- the hotspot, then the receiver (map + decoder + GPS).
#   Task 1  "P25 Appliance - AP"        elevated, hidden window, runs stand_up_ap.ps1 -NoPause
#   Task 2  "P25 Appliance - Receiver"  normal user, +15s so the AP is up first
# Both are battery-aware (the tablet runs on battery) and have no run-time limit.
# Run as administrator.  Pair with auto-login so power-on reaches the desktop by itself.
#
#   -Remove : delete both tasks instead of installing them.
param([switch]$Remove)
$ErrorActionPreference = "Stop"

$AP_TASK   = "P25 Appliance - AP"
$RECV_TASK = "P25 Appliance - Receiver"
function Say($m){ Write-Host $m }

if ($Remove) {
  foreach ($t in $AP_TASK,$RECV_TASK) {
    try { Unregister-ScheduledTask -TaskName $t -Confirm:$false; Say ("Removed: " + $t) }
    catch { Say ("Not present: " + $t) }
  }
  Say ""; Say "Autostart removed."
  Read-Host "Press Enter to close"; exit
}

# ---- locate stand_up_ap.ps1 (next to this installer, or ..\wifi) ----
$here = $PSScriptRoot; if (-not $here) { $here = (Get-Location).Path }
$apScript = $null
foreach ($p in @((Join-Path $here "stand_up_ap.ps1"), (Join-Path $here "..\wifi\stand_up_ap.ps1"))) {
  if (Test-Path $p) { $apScript = (Resolve-Path $p).Path; break }
}
if (-not $apScript) { throw "Could not find stand_up_ap.ps1 next to this installer or in ..\wifi" }
Say ("AP script : " + $apScript)

# ---- ask for the receiver's Start .bat (one file pick) ----
Add-Type -AssemblyName System.Windows.Forms
$dlg = New-Object System.Windows.Forms.OpenFileDialog
$dlg.Title  = "Select the receiver launcher:  Start Claude McNally P25 Receiver.bat"
$dlg.Filter = "Receiver launcher (*.bat)|*.bat|All files (*.*)|*.*"
if ($dlg.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { Say "Cancelled."; Read-Host "Press Enter"; exit }
$recvBat = $dlg.FileName
Say ("Receiver  : " + $recvBat)

$user = "$env:USERDOMAIN\$env:USERNAME"
$set  = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
          -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero)

# ---- Task 1: stand up the AP (elevated, hidden, at logon) ----
$act1  = New-ScheduledTaskAction -Execute "powershell.exe" `
          -Argument ('-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{0}" -NoPause' -f $apScript)
$trg1  = New-ScheduledTaskTrigger -AtLogOn -User $user
$prin1 = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName $AP_TASK -Action $act1 -Trigger $trg1 -Principal $prin1 -Settings $set -Force | Out-Null
Say ("Installed : " + $AP_TASK + "   (elevated, at logon)")

# ---- Task 2: launch the receiver (normal user, at logon +15s) ----
$act2  = New-ScheduledTaskAction -Execute "cmd.exe" -Argument ('/c "{0}"' -f $recvBat)
$trg2  = New-ScheduledTaskTrigger -AtLogOn -User $user
$trg2.Delay = "PT15S"
$prin2 = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $RECV_TASK -Action $act2 -Trigger $trg2 -Principal $prin2 -Settings $set -Force | Out-Null
Say ("Installed : " + $RECV_TASK + "   (normal user, at logon +15s)")

Say ""
Say "=================================================="
Say " Autostart installed. On the next logon the box will:"
Say "   1. stand up the P25-MAP hotspot (elevated, no window)"
Say "   2. start the receiver 15s later (map + decoder + GPS)"
Say ""
Say " TEST IT: reboot (or log off and back on) and watch it"
Say "          come up on its own -- no clicks."
Say " REMOVE : run 'Remove autostart.bat' (or this with -Remove)."
Say ""
Say " Auto-login is a separate one-time step so power-on reaches"
Say " the desktop with no password -- set it after this is proven."
Say "=================================================="
Read-Host "Press Enter to close"
