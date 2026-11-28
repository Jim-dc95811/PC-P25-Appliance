@echo off
rem ============================================================
rem  Pin the box's power state for unattended / field use.
rem  Never sleep, never blank, no hibernate, USB never suspends,
rem  no fast-startup. One-time setup. Needs administrator.
rem ============================================================
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
echo.
echo ===============  PINNING POWER STATE  ===============
echo.

echo [1/9] Never sleep on AC
powercfg /change standby-timeout-ac 0
echo [2/9] Never sleep on battery
powercfg /change standby-timeout-dc 0
echo [3/9] Never blank the screen on AC
powercfg /change monitor-timeout-ac 0
echo [4/9] Never blank the screen on battery
powercfg /change monitor-timeout-dc 0
echo [5/9] Turn hibernation off
powercfg /hibernate off
echo [6/9] USB selective suspend OFF on AC
powercfg /setacvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0
echo [7/9] USB selective suspend OFF on battery
powercfg /setdcvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0
echo [8/9] Apply the active power scheme
powercfg /setactive SCHEME_CURRENT
echo [9/9] Fast Startup OFF (clean cold boots)
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Power" /v HiberbootEnabled /t REG_DWORD /d 0 /f >nul

echo.
echo =================  VERIFY  =================
echo Sleep timeout (both should read 0x00000000):
powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE | findstr /i "Index"
echo USB selective suspend (both should read 0x00000000 = disabled):
powercfg /query SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 | findstr /i "Index"
echo Sleep states still available (hibernate should be gone):
powercfg /a | findstr /i "available not"
echo.
echo ===========================================
echo  Done. Powered = running: no sleep, no USB nap, clean cold boots.
echo  (A reboot makes the USB change fully take hold.)
echo ===========================================
popd
echo.
pause
