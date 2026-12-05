@echo off
rem ============================================================================
rem  Routing Tiles Builder  --  PC P25 Appliance
rem  Pick your state; this downloads the road data, builds the offline Valhalla
rem  routing tiles, and installs them at C:\valhalla_data for the appliance.
rem  Needs the internet once, to install pyvalhalla and download the road data.
rem  The batch reads your choice with set /p and holds the window with pause;
rem  the Python program just does the work -- it never reads the keyboard.
rem ============================================================================
setlocal enabledelayedexpansion
pushd "%~dp0"

set "PYEXE=py -3"
%PYEXE% --version >nul 2>&1
if errorlevel 1 (
  where python >nul 2>&1 && set "PYEXE=python"
)
%PYEXE% --version >nul 2>&1
if errorlevel 1 (
  echo.
  echo Python 3 was not found.
  echo Install Python 3.12 or newer from python.org, tick "Add python.exe to PATH"
  echo on the first screen, then run this again.
  goto :hold
)

echo Checking for pyvalhalla...
%PYEXE% -c "import valhalla" >nul 2>&1
if errorlevel 1 (
  echo Installing pyvalhalla - a one-time step that needs the internet...
  %PYEXE% -m pip install pyvalhalla
)

rem --- show the state menu, printed by the Python program ---
%PYEXE% "%~dp0System Files\routing_tiles_builder.py" --list

rem --- read the choice here in the batch; reliable on a double-click ---
set "NUM="
set /p "NUM=Type your state's number, then press Enter:  "
if not defined NUM (
  echo.
  echo No number entered -- nothing to do.
  goto :hold
)

rem --- hand the number to the Python program to do the build ---
%PYEXE% "%~dp0System Files\routing_tiles_builder.py" --state !NUM!

:hold
echo.
echo ---------------------------------------------------------------
echo  Finished. This window stays open so you can read the result above.
echo ---------------------------------------------------------------
pause
popd
endlocal
