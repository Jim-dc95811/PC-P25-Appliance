# Stand up the box's WIRED access-point feed -- Config A, one shot, for testing.
# Instead of the tablet's own Wi-Fi hotspot, the tablet becomes the gateway +
# DHCP server at 192.168.137.1 on its ETHERNET, feeding an external AP
# (Cudy AP3000 or GL-MT3000) running in Access Point mode (its DHCP OFF).
#
# It does four things, logging each so a failure names itself:
#   1. Make sure the ICS service (SharedAccess) is running
#   2. Clear any existing sharing (incl. a running Wi-Fi hotspot) so the loopback is free
#   3. Share loopback (PUBLIC, the no-uplink anchor) -> Ethernet (PRIVATE) via HNetCfg
#      -> the wire becomes 192.168.137.1 with DHCP, no internet needed
#   4. Open the firewall for the map (:8080), directions (:8090) and feed (:10110)
#
# Run as administrator.  NO internet required (same KM-TEST Loopback anchor the
# Wi-Fi hotspot uses).  -NoPause : skip the "press Enter" at the end.
#
# >>> SMALL TEST, not yet in the boot tasks. Turn the tablet's Mobile Hotspot
#     OFF first (Config A uses the wire, not the internal Wi-Fi). <<<
param([switch]$NoPause)

# ======== which wired NIC goes to the AP ========
# Leave '' to auto-pick the one wired adapter that is Up and is neither the
# loopback nor Wi-Fi. If the tablet has more than one wired NIC, set this to a
# piece of its InterfaceDescription or its exact Name (e.g. 'Realtek USB GbE').
$EthHint = ''
# ================================================

$LogDir = $PSScriptRoot; if (-not $LogDir) { $LogDir = (Get-Location).Path }
$Log = Join-Path $LogDir "stand_up_ics_ethernet_log.txt"
("==== Stand up wired ICS (Config A)  " + (Get-Date) + "  ====") | Out-File $Log -Encoding utf8
function L($m){ $m | Tee-Object -FilePath $Log -Append | Out-Host }
function NormGuid($g){ ($g -replace '[{}]','').ToLower() }

try {
  # ---------- STEP 1: ICS service on ----------
  L ""
  L "STEP 1  Making sure the ICS service (SharedAccess) is running..."
  Set-Service -Name SharedAccess -StartupType Automatic
  if ((Get-Service SharedAccess).Status -ne 'Running') { Start-Service SharedAccess }
  L "        OK  SharedAccess running."

  # ---------- find loopback (public) + Ethernet (private) ----------
  $lo = Get-NetAdapter | Where-Object { $_.InterfaceDescription -like '*KM-TEST Loopback*' } | Select-Object -First 1
  if (-not $lo) { throw "KM-TEST Loopback adapter not found. Install it once (the same one the Wi-Fi hotspot uses): Device Manager > Action > Add legacy hardware > Network adapters > Microsoft > Microsoft KM-TEST Loopback Adapter. Then re-run." }

  if ($EthHint -ne '') {
    $eth = Get-NetAdapter | Where-Object {
             $_.InterfaceDescription -like ("*{0}*" -f $EthHint) -or $_.Name -eq $EthHint
           } | Select-Object -First 1
  } else {
    $eth = Get-NetAdapter -Physical | Where-Object {
             $_.Status -eq 'Up' -and
             $_.InterfaceDescription -notlike '*Loopback*' -and
             $_.InterfaceDescription -notlike '*Wi-Fi*'    -and
             $_.InterfaceDescription -notlike '*Wireless*' -and
             $_.MediaType -ne 'Native 802.11'
           } | Select-Object -First 1
  }
  if (-not $eth) { throw "Wired Ethernet adapter not found or not Up. Plug the AP cable in (or set `$EthHint) and re-run." }
  L ("        loopback = " + $lo.Name  + "  [" + $lo.InterfaceDescription  + "]")
  L ("        ethernet = " + $eth.Name + "  [" + $eth.InterfaceDescription + "]")
  $loGuid  = NormGuid $lo.InterfaceGuid
  $ethGuid = NormGuid $eth.InterfaceGuid

  # ---------- STEP 2: clear any existing sharing ----------
  L ""
  L "STEP 2  Clearing any existing sharing so the loopback is free..."
  $share  = New-Object -ComObject HNetCfg.HNetShare
  $cfgLo  = $null
  $cfgEth = $null
  foreach ($conn in @($share.EnumEveryConnection)) {
    # NetConnectionProps is a parameterized COM method; direct call works on most
    # builds. If a build rejects it, use $share.NetConnectionProps.Invoke($conn).
    $p = $share.NetConnectionProps($conn)
    $g = NormGuid $p.Guid
    $cfg = $share.INetSharingConfigurationForINetConnection($conn)
    if ($cfg.SharingEnabled) { try { $cfg.DisableSharing() } catch {} }
    if ($g -eq $loGuid)  { $cfgLo  = $cfg }
    if ($g -eq $ethGuid) { $cfgEth = $cfg }
  }
  if ((-not $cfgLo) -or (-not $cfgEth)) { throw "Could not map the loopback/Ethernet adapters to ICS connections (GUID match failed)." }
  L "        OK  sharing cleared."

  # ---------- STEP 3: share loopback -> Ethernet ----------
  L ""
  L "STEP 3  Sharing loopback (PUBLIC) -> Ethernet (PRIVATE)..."
  # ICSSHARINGTYPE:  PUBLIC = 0 , PRIVATE = 1
  $cfgLo.EnableSharing(0)
  $cfgEth.EnableSharing(1)
  Start-Sleep -Milliseconds 800
  if ($cfgEth.SharingEnabled) { L "        OK  wire is 192.168.137.1 with DHCP (no uplink needed)." }
  else { L "        WARN  EnableSharing returned but Ethernet SharingEnabled is false -- check the log." }

  # ---------- STEP 4: firewall ----------
  L ""
  L "STEP 4  Opening the firewall for map (:8080), directions (:8090), feed (:10110)..."
  foreach ($port in 8080,8090,10110) {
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
  L ""
  L "==============  WIRED AP FEED (Config A)  =============="
  L ("  Serving on  : " + $eth.Name + "  (the Ethernet)")
  L  "  Box address : http://192.168.137.1:8080   (the map)"
  L  "  DHCP        : the tablet (192.168.137.x to clients)"
  L "======================================================="
  L "Plug the tablet's Ethernet into the AP's LAN/PoE port. The AP must be in"
  L "ACCESS POINT mode with its own DHCP OFF. Join the AP's Wi-Fi from a phone --"
  L "you should get a 192.168.137.x address, then open the box address above."
  L "If the phone warns 'no internet', choose Stay connected / Always."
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
