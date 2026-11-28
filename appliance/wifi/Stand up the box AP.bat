@echo off
rem Stand up the box's Wi-Fi access point. Needs administrator -- one Yes/No prompt.
rem pushd makes this work even from a network \\share path (maps it to a drive letter).
net session >nul 2>&1
if %errorlevel%==0 goto run
echo Requesting administrator...
powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
exit /b
:run
pushd "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "stand_up_ap.ps1"
popd
echo.
pause
