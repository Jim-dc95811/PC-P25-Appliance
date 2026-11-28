@echo off
rem Test the appliance's own map viewer (WebView2, single-purpose, full-screen).
rem The receiver must already be running (its map server on :8080). This opens
rem OUR viewer as a separate local window -- it does NOT touch the map server,
rem so the phone keeps working off :8080 exactly as before.
rem Console stays open so any library-install errors are visible. Close the
rem viewer with Alt+F4.
pushd "%~dp0"
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"
echo Checking the viewer library (pywebview)...
%PYEXE% -c "import webview" 2>nul || %PYEXE% -m pip install pywebview
echo.
echo Opening the map viewer full-screen. Close it with Alt+F4.
%PYEXE% mapviewer.pyw
popd
echo.
pause
