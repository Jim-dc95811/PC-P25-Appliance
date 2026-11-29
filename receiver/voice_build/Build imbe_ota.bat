@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  Building imbe_ota.exe  (the compiled IMBE voice engine)
echo ============================================================
echo.
where gcc >nul 2>nul
if errorlevel 1 (
  echo gcc was not found on your PATH.
  echo.
  echo Install MinGW-w64 once, then run this again:
  echo    winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT
  echo  or unzip WinLibs from https://winlibs.com/ and add its
  echo  mingw64\bin folder to your PATH.
  echo.
  pause
  exit /b 1
)
echo Using: 
where gcc
echo.
gcc -O2 -static -static-libgcc -I mbelib mbelib\*.c imbe_ota.c -lm -o imbe_ota.exe
if errorlevel 1 (
  echo.
  echo *** BUILD FAILED ***  (send me the red text above)
  echo.
  pause
  exit /b 1
)
echo.
echo === DLL dependencies (must be ONLY KERNEL32 + api-ms-win-crt; NO libgcc) ===
objdump -p imbe_ota.exe | findstr /i "DLL Name"
echo.
echo Built: imbe_ota.exe
echo.
echo --- smoke test (feeding 0 frames; should print: QUALITY 0 0) ---
echo.| imbe_ota.exe >nul
echo.
echo If you saw "QUALITY 0 0" just above, the engine runs. Done.
echo Next: copy imbe_ota.exe into the receiver's "System Files" folder.
echo.
pause
