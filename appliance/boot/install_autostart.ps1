# Install the appliance autostart: two scheduled tasks that fire at logon so the
# box comes up on its own -- power/USB hardening, then the full-screen map.
# (v3.27 HOTSPOT-UNDO: the tablet no longer runs its own Wi-Fi/ICS -- a real
#  router owns the LAN; any old 'P25 Appliance - AP' task is removed on install.)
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

# ---- locate appliance_display.pyw and harden_power.ps1 (next to me, or in the repo) ----
$here = $PSScriptRoot; if (-not $here) { $here = (Get-Location).Path }
function Find-File($name, $rels) {
  foreach ($r in $rels) { $p = Join-Path $here $r; if (Test-Path $p) { return (Resolve-Path $p).Path } }
  return $null
}
$orchSrc = Find-File "appliance_display.pyw" @("appliance_display.pyw", "..\kiosk\appliance_display.pyw")
if (-not $orchSrc) { throw "Could not find appliance_display.pyw next to this installer or in ..\kiosk" }
$hardenSrc = Find-File "harden_power.ps1" @("harden_power.ps1", "..\hardening\harden_power.ps1")
if (-not $hardenSrc) { throw "Could not find harden_power.ps1 next to this installer or in ..\hardening" }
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

# ---- v3.27 HOTSPOT-UNDO: no AP script is staged or run (a router owns the LAN). ----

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

# ---- v3.27 HOTSPOT-UNDO: do NOT register a hotspot task. Remove any left by a
#      prior (<=v3.26) install so a stale hotspot can't fire at the next boot. ----
try { Unregister-ScheduledTask -TaskName $AP_TASK -Confirm:$false; Say ('Removed stale hotspot task: ' + $AP_TASK) }
catch { Say ('No prior hotspot task to remove (' + $AP_TASK + ')') }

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
Say "   2. 15s later start the receiver (map server + decoder)"
Say "      and show the map FULL-SCREEN -- no control window, no tab."
Say ""
Say " NETWORK: the tablet no longer runs a hotspot. A real router owns the LAN --"
Say " give the box a STATIC address 192.168.137.1 (mask 255.255.255.0),"
Say " dead-end gateway + DNS 192.168.137.233, and turn its Wi-Fi OFF."
Say " Set the router to 192.168.137.2 (DHCP .3-.7). Map: http://192.168.137.1:8080/"
Say ""
Say " TEST IT: reboot (or log off and back on) and watch it"
Say "          come up to the full-screen map on its own."
Say " Exit the full-screen map with Esc or Alt+F4; REMOVE with 'Remove autostart.bat'."
Say ""
Say " Auto-login (netplwiz) makes login itself hands-off too."
Say "=================================================="
Read-Host "Press Enter to close"
