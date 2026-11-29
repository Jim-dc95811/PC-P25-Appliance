# Install the appliance autostart: two scheduled tasks that fire at logon so the
# box comes up on its own -- the hotspot, then the full-screen map display.
#   Task 1  "P25 Appliance - AP"        elevated, hidden, runs stand_up_ap.ps1 -NoPause
#   Task 2  "P25 Appliance - Receiver"  normal user, +15s, runs the display
#                                       orchestrator (appliance_display.pyw):
#                                       it starts the receiver's map server +
#                                       decoder windowless (no control window,
#                                       no tab) and shows the map FULL-SCREEN,
#                                       and auto-respawns a service if it dies.
# Both are battery-aware (the tablet runs on battery) and have no run-time limit.
# Run as administrator.  Pair with auto-login so power-on reaches the desktop by itself.
#
#   -Remove : delete both tasks instead of installing them.
param([switch]$Remove)
$ErrorActionPreference = "Stop"

$AP_TASK     = "P25 Appliance - AP"
$RECV_TASK   = "P25 Appliance - Receiver"
$HARDEN_TASK = "P25 Appliance - Harden"
function Say($m){ Write-Host $m }

if ($Remove) {
  foreach ($t in $AP_TASK,$RECV_TASK,$HARDEN_TASK) {
    try { Unregister-ScheduledTask -TaskName $t -Confirm:$false; Say ("Removed: " + $t) }
    catch { Say ("Not present: " + $t) }
  }
  Say ""; Say "Autostart removed."
  Read-Host "Press Enter to close"; exit
}

# ---- locate stand_up_ap.ps1 and appliance_display.pyw (next to me, or in the repo) ----
$here = $PSScriptRoot; if (-not $here) { $here = (Get-Location).Path }
function Find-File($name, $rels) {
  foreach ($r in $rels) { $p = Join-Path $here $r; if (Test-Path $p) { return (Resolve-Path $p).Path } }
  return $null
}
$apScript = Find-File "stand_up_ap.ps1" @("stand_up_ap.ps1", "..\wifi\stand_up_ap.ps1")
if (-not $apScript) { throw "Could not find stand_up_ap.ps1 next to this installer or in ..\wifi" }
$orchSrc = Find-File "appliance_display.pyw" @("appliance_display.pyw", "..\kiosk\appliance_display.pyw")
if (-not $orchSrc) { throw "Could not find appliance_display.pyw next to this installer or in ..\kiosk" }
$hardenSrc = Find-File "harden_power.ps1" @("harden_power.ps1", "..\hardening\harden_power.ps1")
if (-not $hardenSrc) { throw "Could not find harden_power.ps1 next to this installer or in ..\hardening" }
Say ("AP script    : " + $apScript)
Say ("Display      : " + $orchSrc)
Say ("Harden       : " + $hardenSrc)

# ---- ask for the receiver's Start .bat, derive its System Files folder ----
Add-Type -AssemblyName System.Windows.Forms
$dlg = New-Object System.Windows.Forms.OpenFileDialog
$dlg.Title  = "Select the receiver launcher:  Start Claude McNally P25 Receiver.bat"
$dlg.Filter = "Receiver launcher (*.bat)|*.bat|All files (*.*)|*.*"
if ($dlg.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { Say "Cancelled."; Read-Host "Press Enter"; exit }
$recvBat = $dlg.FileName
$recvDir = Split-Path -Parent $recvBat
$sysFiles = Join-Path $recvDir "System Files"
if (-not (Test-Path (Join-Path $sysFiles "units_kml.py"))) {
  throw "That receiver has no 'System Files\units_kml.py' -- pick the receiver's own Start .bat."
}
Say ("Receiver     : " + $sysFiles)

# ---- copy the orchestrator to a stable per-user location the task runs from ----
$dest = Join-Path $env:LOCALAPPDATA "P25Appliance"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item $orchSrc (Join-Path $dest "appliance_display.pyw") -Force
$orch = Join-Path $dest "appliance_display.pyw"
Say ("Installed to : " + $orch)

# ---- copy the AP script to that same stable location and point the task THERE,
#      so moving or deleting the setup folder doesn't silently kill the hotspot on
#      the next boot (T2-F). After this the setup folder is disposable. ----
$apDest = Join-Path $dest "stand_up_ap.ps1"
if ((Resolve-Path $apScript).Path -ne $apDest) { Copy-Item $apScript $apDest -Force }
$apScript = $apDest
Say ("AP script    : " + $apScript + "  (stable copy)")

# ---- copy the re-harden script to the same stable location (T3-M) ----
$hardenDest = Join-Path $dest "harden_power.ps1"
if ((Resolve-Path $hardenSrc).Path -ne $hardenDest) { Copy-Item $hardenSrc $hardenDest -Force }
$hardenSrc = $hardenDest
Say ("Harden       : " + $hardenSrc + "  (stable copy)")

# ---- copy our WebView2 display host (P25Display.exe) beside the orchestrator ----
$exeSrc = Find-File "P25Display.exe" @("P25Display.exe", "..\display\out\P25Display.exe", "..\display\P25Display.exe")
if ($exeSrc) {
  Copy-Item $exeSrc (Join-Path $dest "P25Display.exe") -Force
  Say ("Display host  : " + (Join-Path $dest "P25Display.exe"))
} else {
  Say ""
  Say "  WARNING: P25Display.exe not found (looked next to me and in ..\display\out)."
  Say "  The box will show NO map until you place P25Display.exe in:"
  Say ("    " + $dest)
  Say ""
}

# ---- resolve pythonw (windowless) for the display task ----
$pythonw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pythonw) { $pythonw = "pythonw.exe" }   # fall back to PATH at run time
Say ("Python       : " + $pythonw)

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

# ---- Task 2: the full-screen display orchestrator (normal user, at logon +15s) ----
$act2  = New-ScheduledTaskAction -Execute $pythonw -Argument ('"{0}" "{1}"' -f $orch, $sysFiles)
$trg2  = New-ScheduledTaskTrigger -AtLogOn -User $user
$trg2.Delay = "PT15S"
$prin2 = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $RECV_TASK -Action $act2 -Trigger $trg2 -Principal $prin2 -Settings $set -Force | Out-Null
Say ("Installed : " + $RECV_TASK + "   (full-screen display, at logon +15s)")

# ---- Task 3: re-assert the power/USB hardening (elevated, hidden, at logon) ----
#      Idempotent; guards against an update quietly re-enabling USB selective
#      suspend (the overnight silent-decode trigger) or idle sleep (T3-M).
$act3  = New-ScheduledTaskAction -Execute "powershell.exe" `
          -Argument ('-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{0}"' -f $hardenSrc)
$trg3  = New-ScheduledTaskTrigger -AtLogOn -User $user
$prin3 = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest
Register-ScheduledTask -TaskName $HARDEN_TASK -Action $act3 -Trigger $trg3 -Principal $prin3 -Settings $set -Force | Out-Null
Say ("Installed : " + $HARDEN_TASK + "   (re-assert power/USB hardening, at logon)")

Say ""
Say "=================================================="
Say " Autostart installed. On the next logon the box will:"
Say "   1. re-assert the power/USB hardening (elevated, no window)"
Say "   2. stand up the P25-MAP hotspot (elevated, no window)"
Say "   3. 15s later start the receiver (map server + decoder)"
Say "      and show the map FULL-SCREEN -- no control window, no tab."
Say ""
Say " TEST IT: reboot (or log off and back on) and watch it"
Say "          come up to the full-screen map on its own."
Say " Exit the full-screen map with Esc or Alt+F4; REMOVE with 'Remove autostart.bat'."
Say ""
Say " Auto-login (netplwiz) makes login itself hands-off too."
Say "=================================================="
Read-Host "Press Enter to close"
