# Bring up the Windows Wi-Fi hotspot so a phone can join it.
# STEP 1 smoke test: just start the access point and show the name/password to join.
# No content served yet -- we only prove the link comes up and the phone connects.

Add-Type -AssemblyName System.Runtime.WindowsRuntime

# --- helper: wait on one WinRT IAsyncOperation<T> and return its result ---
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, $T) {
    $t = $asTask.MakeGenericMethod($T).Invoke($null, @($op))
    $t.Wait(-1) | Out-Null
    $t.Result
}

# --- load the Windows Runtime types we need ---
[void][Windows.Networking.Connectivity.NetworkInformation, Windows.Networking.Connectivity, ContentType=WindowsRuntime]
[void][Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager, Windows.Networking.NetworkOperators, ContentType=WindowsRuntime]

# --- find a network profile (Windows needs one present even for a local-only hotspot) ---
$profile = [Windows.Networking.Connectivity.NetworkInformation]::GetInternetConnectionProfile()
if ($null -eq $profile) {
    $all = [Windows.Networking.Connectivity.NetworkInformation]::GetConnectionProfiles()
    if ($all.Count -gt 0) { $profile = $all[0] }
}
if ($null -eq $profile) {
    Write-Host ""
    Write-Host "No network profile found at all." -ForegroundColor Yellow
    Write-Host "Windows needs *some* connection present to start the hotspot (internet not required)."
    Write-Host "Plug in Ethernet, or connect Wi-Fi once, then run this again. If it still refuses,"
    Write-Host "that's the known 'no-internet' block -- tell Claude and we'll add the loopback-adapter step."
    exit 1
}

$tm = [Windows.Networking.NetworkOperators.NetworkOperatorTetheringManager]::CreateFromConnectionProfile($profile)

# --- show what the phone should join (reads whatever SSID/password Windows has set) ---
$cfg = $tm.GetCurrentAccessPointConfiguration()
Write-Host ""
Write-Host "==================  HOTSPOT  ==================" -ForegroundColor Cyan
Write-Host ("  Network name (SSID): " + $cfg.Ssid)
Write-Host ("  Password           : " + $cfg.Passphrase)
Write-Host  "  Gateway (this box)  : 192.168.137.1"
Write-Host "==============================================="
Write-Host ""

# --- start it (if it isn't already on) ---
# TetheringOperationalState: 0=Off 1=On 2=InTransition 3=Unknown
if ($tm.TetheringOperationalState -eq 1) {
    Write-Host "Hotspot is ALREADY on." -ForegroundColor Green
} else {
    Write-Host "Starting hotspot..."
    try {
        $res = Await ($tm.StartTetheringAsync()) ([Windows.Networking.NetworkOperators.NetworkOperatorTetheringOperationResult])
        Write-Host ("Start result : " + $res.Status) -ForegroundColor Green
        if ($res.AdditionalErrorMessage) { Write-Host ("Note         : " + $res.AdditionalErrorMessage) -ForegroundColor Yellow }
        Write-Host ("Hotspot state: " + $tm.TetheringOperationalState)
    } catch {
        Write-Host ""
        Write-Host "Could not start the hotspot:" -ForegroundColor Red
        Write-Host $_.Exception.Message -ForegroundColor Red
        Write-Host "(Copy that red line to Claude.)"
        exit 1
    }
}

Write-Host ""
Write-Host "Now join that network from your phone -- you should get an address like 192.168.137.x."
Write-Host "If the phone warns 'no internet', choose Stay connected / Keep."
Write-Host "Leaving this window: the hotspot stays running."
