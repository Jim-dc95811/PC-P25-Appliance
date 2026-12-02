@echo off
setlocal
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"
cd /d "%~dp0"
%PYEXE% "System Files\directions_capture.py" %*
if errorlevel 1 pause
