@echo off
setlocal
pushd "%~dp0"
set "LOG=%~dp0diag_log.txt"

echo ================================================================ > "%LOG%"
echo  ROUTING TILES BUILDER - DIAGNOSTIC  %date% %time% >> "%LOG%"
echo ================================================================ >> "%LOG%"
echo. >> "%LOG%"

echo [1] cwd + files >> "%LOG%"
echo cwd=%cd% >> "%LOG%"
dir /b >> "%LOG%" 2>&1
echo. >> "%LOG%"
echo --- System Files --- >> "%LOG%"
dir /b "System Files" >> "%LOG%" 2>&1
echo. >> "%LOG%"

echo [2] python detection >> "%LOG%"
echo where py: >> "%LOG%"
where py >> "%LOG%" 2>&1
echo where python: >> "%LOG%"
where python >> "%LOG%" 2>&1
echo py -3 --version: >> "%LOG%"
py -3 --version >> "%LOG%" 2>&1
echo python --version: >> "%LOG%"
python --version >> "%LOG%" 2>&1
echo. >> "%LOG%"

set "PYEXE=py -3"
py -3 --version >nul 2>&1
if errorlevel 1 (
  where python >nul 2>&1 && set "PYEXE=python"
)
echo [3] chosen PYEXE=%PYEXE% >> "%LOG%"
echo. >> "%LOG%"

echo [4] import valhalla >> "%LOG%"
%PYEXE% -c "import valhalla, sys; print('valhalla import OK  py', sys.version)" >> "%LOG%" 2>&1
echo errorlevel after import = %errorlevel% >> "%LOG%"
echo. >> "%LOG%"

echo [5] run the builder script (stdin fed empty so it self-exits at the menu) >> "%LOG%"
echo ---------- script output begins ---------- >> "%LOG%"
%PYEXE% "%~dp0System Files\routing_tiles_builder.py" < nul >> "%LOG%" 2>&1
echo ---------- script output ends ---------- >> "%LOG%"
echo exit code = %errorlevel% >> "%LOG%"
echo. >> "%LOG%"
echo [6] build-log written by the script (if any): >> "%LOG%"
if exist "routing_tiles_build_log.txt" (type "routing_tiles_build_log.txt" >> "%LOG%") else (echo   (none) >> "%LOG%")
echo. >> "%LOG%"
echo DONE. >> "%LOG%"

popd
echo.
echo Diagnostic finished. A full log was written next to this file:
echo   diag_log.txt
echo.
pause
endlocal
