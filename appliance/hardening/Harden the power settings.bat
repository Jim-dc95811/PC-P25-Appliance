@echo off
rem ============================================================
rem  Pin the box's power state for unattended / field use.
rem  Never sleep, never blank, no hibernate, USB never suspends,
rem  the power/sleep buttons do NOTHING (can't sleep or off the
rem  box by a press or a bump), no fast-startup. One-time setup.
rem  Needs administrator.
rem ============================================================
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
set "PB=4f971e89-eebd-4455-a8de-9e59040e7347"
set "PBTN=7648efa3-dd9c-4e3e-b566-50f929386280"
set "SBTN=96996bc0-ad50-47ec-923b-6f41874dd9eb"
set "USBG=2a737441-1930-4402-8d77-b2bebba308a3"
set "USBS=48e6b7a6-50f5-4782-a5d4-53bb8f07e226"
echo.
echo ===============  PINNING POWER STATE  ===============
echo.

echo [ 1/13] Never sleep on AC
powercfg /change standby-timeout-ac 0
echo [ 2/13] Never sleep on battery
powercfg /change standby-timeout-dc 0
echo [ 3/13] Never blank the screen on AC
powercfg /change monitor-timeout-ac 0
echo [ 4/13] Never blank the screen on battery
powercfg /change monitor-timeout-dc 0
echo [ 5/13] Turn hibernation off
powercfg /hibernate off
echo [ 6/13] USB selective suspend OFF on AC
powercfg /setacvalueindex SCHEME_CURRENT %USBG% %USBS% 0
echo [ 7/13] USB selective suspend OFF on battery
powercfg /setdcvalueindex SCHEME_CURRENT %USBG% %USBS% 0
echo [ 8/13] Power button = Do nothing (AC)
powercfg /setacvalueindex SCHEME_CURRENT %PB% %PBTN% 0
echo [ 9/13] Power button = Do nothing (battery)
powercfg /setdcvalueindex SCHEME_CURRENT %PB% %PBTN% 0
echo [10/13] Sleep button = Do nothing (AC)
powercfg /setacvalueindex SCHEME_CURRENT %PB% %SBTN% 0
echo [11/13] Sleep button = Do nothing (battery)
powercfg /setdcvalueindex SCHEME_CURRENT %PB% %SBTN% 0
echo [12/13] Apply the active power scheme
powercfg /setactive SCHEME_CURRENT
echo [13/13] Fast Startup OFF (clean cold boots)
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /v HiberbootEnabled /t REG_DWORD /d 0 /f >nul

echo.
echo =================  VERIFY  =================
echo Sleep timeout (both should read 0x00000000):
powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE | findstr /i "Index"
echo USB selective suspend (both should read 0x00000000 = disabled):
powercfg /query SCHEME_CURRENT %USBG% %USBS% | findstr /i "Index"
echo Power button action (both should read 0x00000000 = do nothing):
powercfg /query SCHEME_CURRENT %PB% %PBTN% | findstr /i "Index"
echo Sleep states (hibernate should be gone):
powercfg /a | findstr /i "available not"
echo.
echo ===========================================
echo  Done. Powered = running: no idle sleep, no USB nap, the
echo  buttons won't sleep or power it off, clean cold boots.
echo  To force a hard power-OFF: hold the power button ~15-20s.
echo  (A reboot makes the USB change fully take hold.)
echo ===========================================
popd
echo.
pause
