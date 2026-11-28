@echo off
rem ============================================================
rem  The appliance display: the live map as ONE full-screen
rem  window -- no tabs, no address bar, no menus, no session-
rem  restore. Uses the Edge (Chromium) engine already on the box,
rem  in its OWN isolated profile, so it never touches your normal
rem  Edge or piles up tabs. The map SERVER is untouched, so the
rem  phone keeps working off :8080.  Close with Alt+F4.
rem ============================================================
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" (
  echo Could not find Microsoft Edge. Tell Claude.
  pause
  exit /b
)
start "" "%EDGE%" --kiosk "http://127.0.0.1:8080/" --edge-kiosk-type=fullscreen --no-first-run --no-default-browser-check --user-data-dir="%LOCALAPPDATA%\P25Kiosk"
