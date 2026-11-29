# TEST: start the box hotspot on the LOOPBACK adapter, so it works with NO uplink.
# Proves the Aug-2023 loopback method on this hardware. Run as ADMINISTRATOR.
# Uses the same proven WinRT await/tethering scaffold as stand_up_ap.ps1, but
# selects the Loopback adapter's connection profile (by hardware GUID) instead
# of the internet profile (which is null when there is no uplink).
$Ssid     = "P25-MAP"
$Password = "lookout2026"

$Log = Join-Path $env:TEMP "loopback_hotspot_test.txt"
("==== loopback hotspot test  " + (Get-Date) + "  ====") | Out-File $Log -Encoding utf8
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
  # ---- find the Loopback adapter and its WinRT connection profile ----
  $lb = Get-NetAdapter -Name 'Loopback' -ErrorAction Stop
  $lbGuid = [Guid]$lb.InterfaceGuid
  L ("Loopback adapter GUID : " + $lbGuid)

  [void][Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType=WindowsRuntime]
  [void][Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType=WindowsRuntime]
  $all = [Windows.Networking.Connectivity.NetworkInformation]::GetConnectionProfiles()
  $prof = $null
  foreach ($p in $all) {
    $na = $p.NetworkAdapter
    if ($na -and ([Guid]$na.NetworkAdapterId) -eq $lbGuid) { $prof = $p; break }
  }
  if ($null -eq $prof) { throw "No WinRT connection profile matched the Loopback adapter." }
  L ("Matched loopback profile: '" + $prof.ProfileName + "'")

  $tm = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($prof)
  L ("Tethering manager ready. State = " + $tm.TetheringOperationalState + "  [0=Off 1=On 2=InTransition]")

  # ---- set SSID + password ----
  $cfg = $tm.GetCurrentAccessPointConfiguration()
  if ($cfg.Ssid -ne $Ssid -or $cfg.Passphrase -ne $Password) {
    if ($tm.TetheringOperationalState -eq 1) {
      AwaitOp ($tm.StopTetheringAsync()) ([Windows.Networking.NetworkOperators.NetworkOperatorTetheringOperationResult]) | Out-Null
      Start-Sleep -Milliseconds 500
    }
    $cfg = $tm.GetCurrentAccessPointConfiguration()
    $cfg.Ssid = $Ssid
    $cfg.Passphrase = $Password
    AwaitAct ($tm.ConfigureAccessPointAsync($cfg))
    L "SSID + password set."
  }

  # ---- start the hotspot ----
  if ($tm.TetheringOperationalState -eq 1) {
    L "Hotspot already ON."
  } else {
    $res = AwaitOp ($tm.StartTetheringAsync()) ([Windows.Networking.NetworkOperators.NetworkOperatorTetheringOperationResult])
    L ("StartTethering Status = " + $res.Status + "  (Success = 0)")
    if ($res.AdditionalErrorMessage) { L ("note: " + $res.AdditionalErrorMessage) }
    Start-Sleep -Milliseconds 1000
    L ("State now = " + $tm.TetheringOperationalState + "  (1 = On)")
  }

  # ---- open the firewall for the map + audio ----
  foreach ($port in 8080,8081) {
    $name = "P25 Appliance TCP $port"
    if (-not (Get-NetFirewallRule -DisplayName $name -ErrorAction SilentlyContinue)) {
      New-NetFirewallRule -DisplayName $name -Direction Inbound -Action Allow -Protocol TCP -LocalPort $port -Profile Any | Out-Null
    }
  }

  $cfg = $tm.GetCurrentAccessPointConfiguration()
  L ""
  L "===============  RESULT  ==============="
  L ("  SSID   : " + $cfg.Ssid)
  L ("  Pass   : " + $cfg.Passphrase)
  L ("  State  : " + $tm.TetheringOperationalState + "   (1 = On = SUCCESS)")
  L ("  Phone  : join " + $cfg.Ssid + ", then open  http://192.168.137.1:8080")
  L "========================================"
}
catch {
  L ""
  L "!!!!!!  ERROR  !!!!!!"
  L ("  " + $_.Exception.Message)
  L ("  " + $_.ScriptStackTrace)
}
L ""
L ("Log saved at: " + $Log)
Read-Host "Press Enter to close"
