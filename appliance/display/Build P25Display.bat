@echo off
setlocal
pushd "%~dp0"
echo ==================================================
echo    Building P25 Display  (WebView2 host)
echo ==================================================
echo.

where dotnet >nul 2>&1
if errorlevel 1 (
  echo   The .NET SDK is not installed on THIS PC yet.
  echo   It is a one-time install. Do ONE of these, then run this again:
  echo.
  echo      winget install Microsoft.DotNet.SDK.8
  echo.
  echo   ...or download it from:
  echo      https://dotnet.microsoft.com/download/dotnet/8.0
  echo.
  popd
  pause
  exit /b 1
)

echo   Found .NET SDK version:
dotnet --version
echo.
echo   Building a standalone P25Display.exe ...
echo   (the FIRST build needs internet to fetch the WebView2 engine package)
echo.

dotnet publish "P25Display.csproj" -c Release -o "out" 1>build_log.txt 2>&1
if errorlevel 1 (
  echo.
  echo   BUILD FAILED.  Open  build_log.txt  in this folder to see why.
  popd
  pause
  exit /b 1
)

echo.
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
