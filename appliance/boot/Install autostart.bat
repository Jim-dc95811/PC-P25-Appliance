@echo off
rem Install the appliance autostart (two logon tasks). Needs administrator.
rem pushd makes this work even from a network \\share path.
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "install_autostart.ps1"
popd
echo.
pause
