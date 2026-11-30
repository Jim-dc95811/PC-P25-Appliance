@echo off
cd /d "%~dp0"
echo Catching the receiver in its failed state (passive, read-only)...
echo.
set "PYEXE=py -3"
where py >nul 2>nul || set "PYEXE=python"
%PYEXE% "System Files\catch_drop.py"
echo.
pause
