@echo off
rem Config A test: bring up wired ICS so the tablet feeds an external AP over
rem Ethernet. Needs administrator. Turn the Mobile Hotspot OFF first.
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "stand_up_ics_ethernet.ps1"
popd
echo.
pause
