@echo off
setlocal
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"
echo Installing the Python packages Directions Capture needs...
%PYEXE% -m pip install --upgrade opencv-python pillow numpy
echo.
echo Done. You can close this window and run "Directions Capture.bat".
pause
