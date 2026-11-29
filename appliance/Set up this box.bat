@echo off
rem ============================================================
rem  Set up this box as a P25 appliance, in one click:
rem    - pins the power state (never sleeps, buttons do nothing)
rem    - installs the autostart: Wi-Fi AP + full-screen map display
rem  Needs administrator (one Yes prompt).
rem
rem  FIRST: copy P25Display.exe into the "System Files" folder.
rem  Run this from a LOCAL copy of this folder on the box itself,
rem  not from a network share (the Wi-Fi task is referenced in place).
rem ============================================================
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0System Files"
if not exist "P25Display.exe" (
  echo.
  echo  ============================================================
  echo   STOP -- P25Display.exe is NOT in the System Files folder.
  echo.
  echo   Copy P25Display.exe into:
  echo       %~dp0System Files
  echo   then run this again.
  echo.
  echo   ^(The box shows our own display or nothing -- there is no
  echo    browser fallback, so setup will not proceed without it.^)
  echo  ============================================================
  echo.
  popd
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "provision.ps1"
popd
echo.
pause
