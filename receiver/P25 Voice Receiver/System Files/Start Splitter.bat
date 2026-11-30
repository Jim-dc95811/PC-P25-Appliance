@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1 && (set "PYEXE=py -3") || (set "PYEXE=python")
%PYEXE% -c "import sounddevice,numpy" 2>nul || %PYEXE% -m pip install sounddevice numpy
%PYEXE% "%~dp0splitter.py"
pause
