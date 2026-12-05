@echo off
rem ============================================================================
rem  Routing Tiles Builder  --  PC P25 Appliance
rem  Pick your state; this downloads the road data, builds the offline Valhalla
rem  routing tiles, and installs them at C:\valhalla_data for the appliance.
rem  Needs the internet once (to install pyvalhalla and download the road data).
rem ============================================================================
setlocal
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
  echo Installing pyvalhalla  (one-time, needs internet)...
  %PYEXE% -m pip install pyvalhalla
)

%PYEXE% "%~dp0System Files\routing_tiles_builder.py" %*

:hold
echo.
echo ---------------------------------------------------------------
echo  Finished. This window stays open so you can read the result above.
echo ---------------------------------------------------------------
pause
popd
endlocal
