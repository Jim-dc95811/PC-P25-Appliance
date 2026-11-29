# Re-assert the appliance power/USB hardening. Idempotent -- safe to run every
# logon. Run elevated (the scheduled task's principal is Highest). No prompts,
# no window. Guards against a Windows/vendor update quietly re-enabling USB
# selective suspend (the overnight silent-decode trigger) or idle sleep after
# the one-time "Harden the power settings" was applied at setup (T3-M).
$ErrorActionPreference = "SilentlyContinue"

$PB   = "4f971e89-eebd-4455-a8de-9e59040e7347"   # buttons/lid subgroup
$PBTN = "7648efa3-dd9c-4e3e-b566-50f929386280"   # power-button action
$SBTN = "96996bc0-ad50-47ec-923b-6f41874dd9eb"   # sleep-button action
$USBG = "2a737441-1930-4402-8d77-b2bebba308a3"   # USB settings subgroup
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

# NTFS auto-chkdsk: restore the default boot-time autocheck on all volumes, so a
# dirty volume after a hard power-pull self-heals at the next boot instead of
# coming up read-only or needing a manual check.
cmd /c "chkntfs /d" | Out-Null

# Leave a one-line timestamped trail that this ran -- a field box must leave
# evidence. Best-effort; never fails the task.
try {
  $dir = Join-Path $env:LOCALAPPDATA "P25Appliance"
  New-Item -ItemType Directory -Force -Path $dir | Out-Null
  Add-Content (Join-Path $dir "harden_log.txt") `
    ((Get-Date -Format "yyyy-MM-dd HH:mm:ss") + "  power/USB hardening re-asserted")
} catch {}
