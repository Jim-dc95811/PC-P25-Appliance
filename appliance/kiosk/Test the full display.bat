@echo off
rem Manual test of the appliance display orchestrator: it starts the receiver's
rem map server + decoder (windowless, no control window, no tab) and opens the
rem map full-screen. Console stays open showing status. Close the map with
rem Alt+F4; stop this test with Ctrl+C in this window.
rem
rem IMPORTANT: stop the normal receiver first (click Stop on its control window)
rem so its map server frees the ports, then run this.
pushd "%~dp0"
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"
%PYEXE% appliance_display.pyw "C:\Claude McNally P25 Receiver v2.6\System Files"
popd
echo.
pause
