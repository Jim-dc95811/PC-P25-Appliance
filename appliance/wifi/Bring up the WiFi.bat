@echo off
rem Starts the Wi-Fi hotspot. Needs administrator -- you'll get one Yes/No prompt.
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "bringup_wifi.ps1"
echo.
pause
