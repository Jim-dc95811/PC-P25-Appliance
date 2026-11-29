@echo off
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath %~f0 -Verb RunAs"
exit /b
:run
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0System Files\unstrip_appliance.ps1"
echo.
pause
