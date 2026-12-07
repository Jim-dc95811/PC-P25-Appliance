@echo off
cd /d "%~dp0"
title Claude McNally P25 Receiver v4.1
echo ============================================================
echo   CLAUDE McNALLY'S P25 RECEIVER  v4.1  -  one grand install
echo   Splitter grabs the radio sound card, the map reads it for
echo   GPS, and dsd-fme reads it for voice.  All in this folder.
echo ============================================================
echo.
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"

rem --- Python must be present. If neither py nor python runs, offer to install
rem     it: visible winget first, else open python.org. Never a silent download. ---
%PYEXE% -c "import sys" >nul 2>nul && goto havepython
echo.
echo Python 3 was not found on this PC.
where winget >nul 2>nul || goto nowinget
echo Installing Python 3.13 with winget (a Windows install window may appear) ...
winget install -e --id Python.Python.3.13 --accept-package-agreements --accept-source-agreements
echo.
echo ------------------------------------------------------------
echo  Python was just installed. CLOSE this window and double-click
echo  "Start Claude McNally P25 Receiver" again to finish setup.
echo ------------------------------------------------------------
pause
exit /b 0

:nowinget
echo This PC has no winget, so install Python by hand:
echo   1. The download page will open in your browser.
echo   2. Get "Windows installer (64-bit)", run it, and
echo      TICK "Add python.exe to PATH" on the first screen.
echo   3. Then double-click Start again.
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 0

:havepython
rem One-time only: the receiver's libraries. (The splitter installs its own,
rem sounddevice + numpy, from its Start Splitter.bat.)
rem Split per concern so ONE failing install can't block the others: the decoder,
rem then the camera / QR scanner, then OPTIONAL offline directions. pyvalhalla is
rem heavy and may lack a wheel for this Python -- if it fails the appliance still
rem runs, routing just won't draw. (The old single line bundled all three, so a
rem pyvalhalla failure took opencv+pillow down with it and the camera went dark.)
%PYEXE% -c "import numpy, scipy, serial" 2>nul || (echo Setting up the decoder ^(one-time install^) ... && %PYEXE% -m pip install numpy scipy pyserial)
%PYEXE% -c "import cv2, PIL" 2>nul || (echo Setting up the camera / QR scanner ^(one-time install^) ... && %PYEXE% -m pip install opencv-python pillow)
%PYEXE% -c "import valhalla" 2>nul || (echo Setting up offline directions ^(optional, one-time install^) ... && %PYEXE% -m pip install pyvalhalla==3.9.3)
%PYEXE% -c "import valhalla" 2>nul || echo    NOTE: offline directions ^(pyvalhalla^) is not installed - the appliance still runs, turn-by-turn just won't draw. Retry pip install pyvalhalla==3.9.3 later while online.
if not exist "%~dp0Maps" mkdir "%~dp0Maps"

REM --- 1) SPLITTER FIRST: grabs the card (exclusive), serves PCM on 127.0.0.1:7355 ---
netstat -an | findstr "127.0.0.1:7355" | findstr LISTENING >nul
if not errorlevel 1 goto haveSplit
echo Starting the audio splitter (grabs the radio sound card)...
start "P25 Audio Splitter" /MIN /D "%~dp0P25 Voice Receiver\System Files" "Start Splitter.bat"
echo Waiting for the splitter to come up on 127.0.0.1:7355 ...
set /a tries=0
:waitloop
set /a tries+=1
if %tries% gtr 40 goto nosplit
timeout /t 1 /nobreak >nul
netstat -an | findstr "127.0.0.1:7355" | findstr LISTENING >nul
if errorlevel 1 goto waitloop
:haveSplit
echo Splitter is up on 127.0.0.1:7355.

REM --- 2) RECEIVER: the map + MY POSITION, reads 7355. No black windows. ---
set "PYWEXE=pythonw"
where pythonw >nul 2>nul || set "PYWEXE=%PYEXE%"
echo Starting the map receiver...
start "Claude McNally's P25 Receiver" %PYWEXE% "System Files\traveler_launch.pyw"

REM --- 3) dsd-fme LAST, on a delay so the three don't slam the CPU at boot ---
echo Giving the box a moment, then starting dsd-fme (voice)...
timeout /t 8 /nobreak >nul
set "DSD="
if exist "%~dp0P25 Voice Receiver\dsd-fme-portable\start-dsd-fme.bat" set "DSD=%~dp0P25 Voice Receiver\dsd-fme-portable"
if not defined DSD if exist "C:\Dump\dsd-fme-portable\start-dsd-fme.bat" set "DSD=C:\Dump\dsd-fme-portable"
if not defined DSD goto nodsd
echo Starting dsd-fme (decodes and plays the voice)...
start "DSD-FME Voice" /D "%DSD%" "start-dsd-fme.bat"

echo.
echo ------------------------------------------------------------
echo  All three are up: splitter + map receiver + dsd-fme voice.
echo  The map control window is open; key your radio to hear voice.
echo  You can close THIS window.
echo ------------------------------------------------------------
exit /b 0

:nosplit
echo.
echo *** Could not reach the splitter on 127.0.0.1:7355 after 40 seconds. ***
echo Look at the "P25 Audio Splitter" window for the error
echo (usually Python not installed, or the radio sound card not found).
echo.
pause
exit /b 1

:nodsd
echo.
echo *** Could not find dsd-fme. ***
echo Expected the "dsd-fme-portable" folder at:
echo   "%~dp0P25 Voice Receiver\dsd-fme-portable"
echo.
pause
exit /b 1
