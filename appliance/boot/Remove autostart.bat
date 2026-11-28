@echo off
rem Remove the appliance autostart (deletes both logon tasks). Needs administrator.
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "install_autostart.ps1" -Remove
popd
echo.
pause
