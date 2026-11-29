# Stand up the box's access point -- field-ready, one shot.
# Does four things, logging each so a failure names itself:
#   1. Disable the hotspot's auto-off  (icssvc PeerlessTimeoutEnabled = 0) so it holds with no phone joined
#   2. Set a recognizable SSID + crew password
#   3. Start the hotspot (WinRT tethering API -- works even when the GUI toggle is greyed out)
#   4. Open the firewall for the map (:8080) and audio (:8081) so the phone can reach them
# Run as administrator.  NO internet required: with no uplink it hosts on the
# Microsoft KM-TEST Loopback adapter (install once, per the error message / docs).
# -NoPause : skip the "press Enter" at the end (used by the boot autostart task).
param([switch]$NoPause)

# ======== Wi-Fi identity ========
# The PASSWORD is the SAME on every box, on purpose: this hotspot carries no
# internet and no secrets -- just the offline map -- so the key is a convenience
# to join, not a perimeter to defend. The SSID is UNIQUE per box (P25-MAP-XXXX)
# so two boxes in range don't collide and a crew can tell them apart.
# provision.ps1 writes this box's SSID (+ the shared pass) to
#   %LOCALAPPDATA%\P25Appliance\wifi.txt   (SSID=... / PASS=...); if present it
# overrides the fallbacks below.
$Password = "thisistheway"         # shared across ALL boxes by design (change here)
$Ssid     = "P25-MAP"              # fallback; provision sets a per-box P25-MAP-XXXX
$WifiFrom = "built-in defaults (run provision.ps1 to set this box's unique SSID)"
$wifiFile = Join-Path $env:LOCALAPPDATA "P25Appliance\wifi.txt"
if (Test-Path $wifiFile) {
  foreach ($line in (Get-Content $wifiFile)) {
    if ($line -match '^\s*SSID\s*=\s*(.+?)\s*$') { $Ssid = $Matches[1] }
    if ($line -match '^\s*PASS\s*=\s*(.+?)\s*$') { $Password = $Matches[1] }
  }
  $WifiFrom = $wifiFile
}
# ==========================================

$LogDir = $PSScriptRoot; if (-not $LogDir) { $LogDir = (Get-Location).Path }
$Log = Join-Path $LogDir "stand_up_ap_log.txt"
("==== Stand up AP  " + (Get-Date) + "  ====") | Out-File $Log -Encoding utf8
function L($m){ $m | Tee-Object -FilePath $Log -Append | Out-Host }

# ---- WinRT await helpers (IAsyncOperation<T> and IAsyncAction) ----
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$wrx = [System.WindowsRuntimeSystemExtensions].GetMethods()
$asTaskOp = ($wrx | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
$asTaskAct = ($wrx | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' })[0]
function AwaitOp($op,$T){ $t=$asTaskOp.MakeGenericMethod($T).Invoke($null,@($op)); $t.Wait(-1)|Out-Null; $t.Result }
function AwaitAct($op){ $t=$asTaskAct.Invoke($null,@($op)); $t.Wait(-1)|Out-Null }

try {
  # ---------- STEP 1: disable auto-off ----------
  L ""
  L "STEP 1  Disabling hotspot auto-off (so it stays up with no phone joined)..."
  try {
    $key = "HKLM:\SYSTEM\CurrentControlSet\Services\icssvc\Settings"
    Stop-Service icssvc -Force -ErrorAction SilentlyContinue
    if (-not (Test-Path $key)) { New-Item -Path $key -Force | Out-Null }
    New-ItemProperty -Path $key -Name PeerlessTimeoutEnabled -Value 0 -PropertyType DWord -Force | Out-Null
    Start-Service icssvc -ErrorAction SilentlyContinue
    Start-Sleep -Milliseconds 800
    L "        OK  PeerlessTimeoutEnabled = 0 (auto-off disabled)."
  } catch { L ("        FAILED: " + $_.Exception.Message) }

  # ---------- load tethering manager ----------
  [void][Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType=WindowsRuntime]
  [void][Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType=WindowsRuntime]

  # Prefer the Microsoft KM-TEST Loopback adapter's profile: a dummy NIC that
  # gives tethering a connection to host from even with NO internet uplink
  # (proven on the tablet 2026-11-28). Found by DRIVER DESCRIPTION, so it works
  # no matter what the adapter has been named. Hosting on loopback also keeps
  # the hotspot a self-contained local net (clients get 192.168.137.x, box .1),
  # the same whether or not a real uplink happens to be plugged in.
  $prof = $null
  $lb = Get-NetAdapter | Where-Object { $_.InterfaceDescription -like '*KM-TEST Loopback*' } | Select-Object -First 1
  if ($lb) {
    $lbGuid = [Guid]$lb.InterfaceGuid
    foreach ($p in [Windows.Networking.Connectivity.NetworkInformation]::GetConnectionProfiles()) {
      $na = $p.NetworkAdapter
      if ($na -and ([Guid]$na.NetworkAdapterId) -eq $lbGuid) { $prof = $p; break }
    }
    if ($prof) { L ("        using loopback adapter '" + $lb.Name + "' -- no uplink needed") }
    else { L "        loopback adapter present but no profile yet; falling back to an uplink profile" }
  } else {
    L "        (no loopback adapter found; using the internet / first available profile)"
  }

  # Fallbacks: a real uplink profile, else whatever profile Windows has.
  if ($null -eq $prof) { $prof = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile() }
  if ($null -eq $prof) {
    $all = [Windows.Networking.Connectivity.NetworkInformation]::GetConnectionProfiles()
    if ($all.Count -gt 0) { $prof = $all[0] }
  }
  if ($null -eq $prof) { throw "No network profile present. On a no-uplink box, install the Microsoft KM-TEST Loopback Adapter once: Device Manager > Action > Add legacy hardware > Network adapters > Microsoft > Microsoft KM-TEST Loopback Adapter. Then re-run." }
  $tm = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($prof)
  L ("        (tethering manager ready; current state = " + $tm.TetheringOperationalState + "  [0=Off 1=On 2=InTransition])")

  # ---------- STEP 2: set SSID + password ----------
  L ""
  L ("STEP 2  Setting network name = '" + $Ssid + "'  password = '" + $Password + "' ...")
  try {
    $cur = $tm.GetCurrentAccessPointConfiguration()
    if ($cur.Ssid -ne $Ssid -or $cur.Passphrase -ne $Password) {
      if ($tm.TetheringOperationalState -eq 1) {
        L "        (hotspot was on; stopping to reconfigure)"
        AwaitOp ($tm.StopTetheringAsync()) ([Windows.Networking.NetworkOperators.NetworkOperatorTetheringOperationResult]) | Out-Null
        Start-Sleep -Milliseconds 500
      }
      $cfg = $tm.GetCurrentAccessPointConfiguration()
      $cfg.Ssid = $Ssid
      $cfg.Passphrase = $Password
      AwaitAct ($tm.ConfigureAccessPointAsync($cfg))
      L "        OK  name and password set."
    } else {
      L "        OK  already set to that name and password."
    }
  } catch { L ("        FAILED: " + $_.Exception.Message) }

  # ---------- STEP 3: start the hotspot (verify + retry) ----------
  # State codes: 0 = Off, 1 = On, 2 = InTransition. We call Start only when Off,
  # wait out InTransition, re-read the real state, and retry a few times -- so a
  # slow or flaky bring-up self-heals instead of being reported "started" while
  # actually Off. The final line says VERIFIED on or FAILED, from the live state.
  L ""
  L "STEP 3  Starting the hotspot (verify + retry)..."
  $tries = 5
  for ($i = 1; $i -le $tries; $i++) {
    # ICS may still report InTransition right after the STEP 1 restart -- let it
    # settle to a stable state (up to ~6s) before deciding whether to call Start.
    for ($w = 0; $w -lt 12; $w++) {
      if ($tm.TetheringOperationalState -ne 2) { break }
      Start-Sleep -Milliseconds 500
    }
    if ($tm.TetheringOperationalState -eq 1) { break }   # already On -> done
    # Not On -> start it (call Start whenever it is not On, the proven behavior).
    try {
      $res = AwaitOp ($tm.StartTetheringAsync()) ([Windows.Networking.NetworkOperators.NetworkOperatorTetheringOperationResult])
      L ("        attempt " + $i + ": StartTethering Status = " + $res.Status + "  (Success=0)")
      if ($res.AdditionalErrorMessage) { L ("        note: " + $res.AdditionalErrorMessage) }
    } catch { L ("        attempt " + $i + " FAILED to call Start: " + $_.Exception.Message) }
    # wait up to 8s for it to reach On
    for ($w = 0; $w -lt 16; $w++) {
      Start-Sleep -Milliseconds 500
      if ($tm.TetheringOperationalState -eq 1) { break }
    }
    if ($tm.TetheringOperationalState -eq 1) { break }
    if ($i -lt $tries) { L ("        not On yet (state " + $tm.TetheringOperationalState + "); retrying..."); Start-Sleep -Milliseconds 1000 }
  }
  if ($tm.TetheringOperationalState -eq 1) { L "        OK  hotspot is ON (verified)." }
  else { L ("        FAILED: hotspot did not reach On after " + $tries + " attempts (state = " + $tm.TetheringOperationalState + ").") }

  # ---------- STEP 4: open the firewall for the map + audio ----------
  L ""
  L "STEP 4  Opening the firewall for the map (:8080) and audio (:8081)..."
  foreach ($port in 8080,8081) {
    try {
      $name = "P25 Appliance TCP $port"
      if (-not (Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue)) {
        New-NetFirewallRule -DisplayName $name -Direction Inbound -Action Allow `
          -Protocol TCP -LocalPort $port -Profile Any | Out-Null
        L ("        OK  opened TCP $port")
      } else { L ("        OK  TCP $port already open") }
    } catch { L ("        FAILED port ${port}: " + $_.Exception.Message) }
  }

  # ---------- final readout ----------
  $cfg = $tm.GetCurrentAccessPointConfiguration()
  L ""
  L "==================  BOX HOTSPOT  =================="
  L ("  Network name : " + $cfg.Ssid)
  L ("  Password     : " + $cfg.Passphrase)
  L ("  Identity src : " + $WifiFrom)
  L ("  Box address  : http://192.168.137.1:8080   (the map)")
  L ("  State        : " + $tm.TetheringOperationalState + "  (1 = On)")
  L "=================================================="
  L "Join that network from a phone -- you should get a 192.168.137.x address,"
  L "then open the box address above. If the phone warns 'no internet', choose Stay connected / Always."
}
catch {
  L ""
  L "!!!!!!!!  ERROR  !!!!!!!!"
  L ("Message : " + $_.Exception.Message)
  L ("Where   : " + $_.ScriptStackTrace)
}
L ""
L ("Log saved at: " + $Log)
if (-not $NoPause) { Read-Host "Press Enter to close this window" }
