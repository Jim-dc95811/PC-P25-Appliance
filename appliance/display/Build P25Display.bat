@echo off
setlocal enabledelayedexpansion
pushd "%~dp0"
echo ==================================================
echo    Building P25 Display  (WebView2 host)
echo ==================================================
echo.

rem --- a dotnet RUNTIME alone is not enough; we need the SDK ---
set "HAVESDK="
for /f "delims=" %%v in ('dotnet --list-sdks 2^>nul') do set "HAVESDK=1"
if not defined HAVESDK (
  echo   No .NET SDK is installed on this PC.
  echo   ^(A dotnet runtime by itself cannot build - you need the SDK.^)
  echo.
  echo   One-time install, then run this file again:
  echo.
  echo      winget install Microsoft.DotNet.SDK.8
  echo.
  echo   ...or download "SDK x64" from:
  echo      https://dotnet.microsoft.com/download/dotnet/8.0
  echo.
  popd
  pause
  exit /b 1
)

echo   .NET SDK(s) found:
dotnet --list-sdks
echo.
echo   Building a standalone P25Display.exe ...
echo   (the FIRST build needs internet to fetch the WebView2 engine package)
echo.

if exist "out" rmdir /s /q "out"
dotnet publish "P25Display.csproj" -c Release -o "out" 1>build_log.txt 2>&1
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto fail
if not exist "out\P25Display.exe" goto fail

echo   DONE.
echo   Your program is:
echo       %~dp0out\P25Display.exe
echo.
echo   Copy the whole  out  folder to the tablet, then run P25Display.exe
echo   (the receiver / map server must be running, or the display will just
echo    wait on a black screen and come up by itself the moment it is).
echo.
popd
pause
exit /b 0

:fail
echo.
echo   BUILD FAILED.  Open  build_log.txt  in this folder to see why.
echo   (It will be in the same folder as this file.)
popd
pause
exit /b 1
