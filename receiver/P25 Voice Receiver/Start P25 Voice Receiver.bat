@echo off
title P25 Voice Receiver
echo ============================================================
echo   P25 VOICE RECEIVER
echo   Splitter grabs the radio sound card, dsd-fme plays the voice.
echo ============================================================
echo.

REM --- 1) make sure the splitter is up on 127.0.0.1:7355 -------------------
netstat -an | findstr "127.0.0.1:7355" | findstr LISTENING >nul
if not errorlevel 1 (
  echo Splitter already running - reusing it.
  goto findsd
)

echo Starting the audio splitter (grabs the radio sound card)...
start "P25 Audio Splitter" /D "%~dp0System Files" "Start Splitter.bat"

echo Waiting for the splitter to come up on 127.0.0.1:7355 ...
set /a tries=0
:waitloop
set /a tries+=1
if %tries% gtr 40 goto nosplit
timeout /t 1 /nobreak >nul
netstat -an | findstr "127.0.0.1:7355" | findstr LISTENING >nul
if errorlevel 1 goto waitloop
echo Splitter is up.

REM --- 2) find dsd-fme wherever it is --------------------------------------
:findsd
set "DSD="
if exist "%~dp0dsd-fme-portable\start-dsd-fme.bat" set "DSD=%~dp0dsd-fme-portable"
if not defined DSD if exist "%~dp0System Files\dsd-fme-portable\start-dsd-fme.bat" set "DSD=%~dp0System Files\dsd-fme-portable"
if not defined DSD if exist "C:\Dump\dsd-fme-portable\start-dsd-fme.bat" set "DSD=C:\Dump\dsd-fme-portable"
if not defined DSD goto nodsd

echo Starting dsd-fme (decodes and plays the voice)...
start "DSD-FME Voice" /D "%DSD%" "start-dsd-fme.bat"
echo.
echo ------------------------------------------------------------
echo Both are running in their own windows.
echo Key your radio to hear P25 voice.
echo Close those two windows to stop.
echo ------------------------------------------------------------
echo.
echo (You can close THIS window.)
exit /b 0

:nosplit
echo.
echo *** Could not reach the splitter on 127.0.0.1:7355 after 40 seconds. ***
echo Look at the "P25 Audio Splitter" window for an error
echo (usually Python not installed, or the sound card not found).
echo.
pause
exit /b 1

:nodsd
echo.
echo *** Could not find dsd-fme. ***
echo Put the "dsd-fme-portable" folder in one of these:
echo   - this folder (next to this .bat)
echo   - the "System Files" folder
echo   - C:\Dump
echo.
pause
exit /b 1
