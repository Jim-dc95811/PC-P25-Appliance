"""
Appliance display orchestrator.

Starts the SEALED receiver's two services -- the map server (units_kml.py)
and the OTA decoder (traveler_pc.py) -- exactly the way the receiver's own
launcher does (same args, same env, windowless), but with NO control window
and NO browser tab. Then it shows the live map full-screen through our own
lean WebView2 host (P25Display.exe) -- no browser application, no chrome,
no tabs, and deliberately NO browser fallback: it is our host or nothing, so
a broken display fails loud instead of silently reverting to a browser. It
also keeps watch: if a service dies it is relaunched (auto-respawn).

The engine files are only INVOKED here, never modified.

Usage:  pythonw appliance_display.pyw "<path to receiver's System Files>"
The map server binds the network (0.0.0.0:8080) exactly as before, so the
phone keeps working; the display is just a local client of it.

Reliability (hardening T1-B/T1-C):
  * Durable append log + heartbeat in this script's own folder
    (orchestrator_log.txt), because under pythonw there is no console, so a
    field failure would otherwise be invisible and undiagnosable.
  * Child logs are APPENDED (not truncated), so crash evidence survives a
    respawn; they are rotated when large.
  * The decoder's Python deps are verified once at startup; if any are
    missing the decoder can only crash-loop, so we log that LOUD.
"""
import os
import sys
import time
import glob
import threading
import subprocess
import urllib.request

URL = "http://127.0.0.1:8080/"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0   # CREATE_NO_WINDOW
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

APPDIR = os.path.dirname(os.path.abspath(__file__))
ORCH_LOG = os.path.join(APPDIR, "orchestrator_log.txt")
LOG_CAP = 2 * 1024 * 1024   # rotate a log once it passes ~2 MB
DECODER_DEPS = ("numpy", "scipy", "sounddevice", "serial")  # serial = pyserial
RESTART_PAUSE = 3.0      # pause before a crash respawn (systemd RestartSec-style)
CRASH_CAP = 3            # give up relaunching the display after this many crashes...
CRASH_WINDOW = 60.0      # ...within this many seconds (systemd StartLimit-style guard)
SINGLE_INST_PORT = 8099  # localhost single-instance lock (NOT a served port)
_LOCK_SOCK = None        # held for process life so a 2nd orchestrator can't start


def _rotate(path):
    """Keep one previous copy so a log can't grow without bound."""
    try:
        if os.path.isfile(path) and os.path.getsize(path) > LOG_CAP:
            bak = path + ".1"
            try:
                if os.path.exists(bak):
                    os.remove(bak)
            except OSError:
                pass
            os.replace(path, bak)
    except OSError:
        pass


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S  ") + str(msg)
    try:
        print(line, flush=True)
    except Exception:
        pass
    try:
        _rotate(ORCH_LOG)
        with open(ORCH_LOG, "a", encoding="utf-8", errors="replace") as f:
            f.write(line + "\n")
    except Exception:
        pass


# The decoder's own name-hints (traveler_pc.DEV_HINTS). Kept in sync so our
# "can the decoder auto-pick the card?" test matches what it actually does.
DEV_HINTS = ("blaster", "sb play", "usb audio", "usb-audio", "usb pnp", "line (")


def hinted_input_exists():
    """True if an input matches the decoder's name-hints. When it does, the
    decoder resolves the radio card BY NAME on every start, so we must NOT pin a
    device index -- a baked-in index goes stale after a USB re-enumeration and a
    respawn would reopen the wrong card (hardening T3-K)."""
    try:
        import sounddevice as sd
        names = [d["name"].lower() for d in sd.query_devices()
                 if d.get("max_input_channels", 0) > 0]
    except Exception:
        return False
    return any(any(h in n for h in DEV_HINTS) for n in names)


def pick_device():
    """Fallback index only -- used when NO card matches a name-hint, so the
    decoder can't auto-pick and would otherwise prompt (which a windowless
    process can't answer). Prefer a USB sound card, else the first input."""
    try:
        import sounddevice as sd
        ins = [(i, d["name"]) for i, d in enumerate(sd.query_devices())
               if d.get("max_input_channels", 0) > 0]
    except Exception:
        return None
    for i, name in ins:
        if any(h in name.lower() for h in DEV_HINTS):
            return i
    return ins[0][0] if ins else None


def check_deps(pyexe):
    """Verify the decoder's imports once; a miss means it can only crash-loop."""
    try:
        r = subprocess.run([pyexe, "-c", "import numpy, scipy, sounddevice, serial"],
                           creationflags=NO_WINDOW,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=60)
        return r.returncode == 0
    except Exception:
        return False


def dep_warn_bg(pyexe):
    """Run the dep check OFF the boot path (importing scipy is slow) and warn
    loud only if something is missing -- the services don't wait on this."""
    if not check_deps(pyexe):
        log("*** WARNING: a decoder dependency (%s) is MISSING ***"
            % ", ".join(DECODER_DEPS))
        log("*** the map will show but NOTHING will decode (no units/position/audio).")
        log("*** run 'py -3 -m pip install numpy scipy sounddevice pyserial' on this box.")


def spawn(pyexe, script, cwd, env, logname, *args):
    path = os.path.join(cwd, logname)
    _rotate(path)
    try:
        f = open(path, "a", buffering=1, encoding="utf-8", errors="replace")
        f.write(time.strftime("\n==== started %Y-%m-%d %H:%M:%S ====\n"))
    except OSError:
        f = None
    try:
        return subprocess.Popen([pyexe, script, *args], cwd=cwd, env=env,
                                creationflags=NO_WINDOW,
                                stdout=(f or subprocess.DEVNULL),
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    except Exception as e:
        log("could not start %s: %s" % (os.path.basename(script), e))
        return None


def server_up():
    try:
        _opener.open(URL, timeout=2)
        return True
    except Exception:
        return False


def clean_old_nmea(sysfiles):
    """The engine writes a new live_nmea_*.log every run; drop ones > 2 days old."""
    cutoff = time.time() - 2 * 86400
    try:
        for p in glob.glob(os.path.join(sysfiles, "live_nmea_*.log")):
            try:
                if os.path.getmtime(p) < cutoff:
                    os.remove(p)
            except OSError:
                pass
    except Exception:
        pass


def display_exe():
    """Our lean WebView2 host, looked for next to this script first."""
    for p in (os.path.join(APPDIR, "P25Display.exe"),
              os.path.join(os.path.expandvars(r"%LOCALAPPDATA%"),
                           "P25Appliance", "P25Display.exe")):
        if os.path.isfile(p):
            return p
    return None


def launch_display():
    """Our host, or nothing. No browser fallback -- fail loud, by design."""
    exe = display_exe()
    if not exe:
        log("P25Display.exe not found - NO display will be shown (by design).")
        log("Put P25Display.exe next to this script or in %LOCALAPPDATA%\\P25Appliance.")
        return None
    try:
        log("Opening the full-screen map (P25Display).")
        return subprocess.Popen([exe, URL])
    except Exception as e:
        log("could not start P25Display: %s - NO display (by design)." % e)
        return None


def single_instance():
    """Hold a localhost socket so a second orchestrator can't start and fight the
    first (e.g. the logon task firing twice). Released automatically on exit."""
    global _LOCK_SOCK
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", SINGLE_INST_PORT))   # no SO_REUSEADDR: a 2nd bind fails
        _LOCK_SOCK = s
        return True
    except OSError:
        return False


def main():
    if not single_instance():
        log("another orchestrator is already running - exiting (single-instance).")
        return
    if len(sys.argv) < 2:
        log("Usage: appliance_display.pyw \"<path to receiver's System Files>\"")
        return
    sysfiles = os.path.abspath(sys.argv[1])
    units = os.path.join(sysfiles, "units_kml.py")
    decoder = os.path.join(sysfiles, "traveler_pc.py")
    if not (os.path.isfile(units) and os.path.isfile(decoder)):
        log("Receiver not found at: %s" % sysfiles)
        log("(need units_kml.py and traveler_pc.py there)")
        return

    log("==== orchestrator starting ====")
    log("receiver System Files: %s" % sysfiles)

    pkg = os.path.dirname(sysfiles)
    maps = os.path.join(pkg, "Maps")
    try:
        os.makedirs(maps, exist_ok=True)
    except OSError:
        pass
    env = dict(os.environ)
    env.setdefault("LOOKOUT_MAP_ROOTS", maps)

    clean_old_nmea(sysfiles)

    # Windowless children: pythonw if we can find it, else whatever launched us.
    pyexe = sys.executable
    if os.name == "nt":
        cand = os.path.join(os.path.dirname(pyexe), "pythonw.exe")
        if os.path.isfile(cand):
            pyexe = cand

    # T3-K: if the decoder can find the radio card by name (a hint match),
    # do NOT pass a device index -- let it re-resolve the card by name on EVERY
    # start, so a respawn after a USB re-enumeration never reopens a stale index.
    # Only pin an index when no name matches (the decoder would otherwise prompt,
    # which this windowless process can't answer).
    dec_args = ["--serve", "--self-gps"]
    dec_dev_note = "auto (by name)"
    if not hinted_input_exists():
        dev = pick_device()
        if dev is not None:
            dec_args.append("--device=%d" % dev)
            dec_dev_note = "pinned device %d (no name-hint match)" % dev
        else:
            dec_dev_note = "no input device found"

    log("Starting map server ...")
    srv = spawn(pyexe, units, sysfiles, env, "map_server_log.txt")
    log("Starting decoder [%s] ..." % dec_dev_note)
    dec = spawn(pyexe, decoder, sysfiles, env, "decoder_log.txt", *dec_args)

    # Diagnostic only -- OFF the boot path (importing scipy is slow).
    threading.Thread(target=dep_warn_bg, args=(pyexe,), daemon=True).start()

    log("Waiting for the map server ...")
    up = False
    for _ in range(120):
        if server_up():
            up = True
            break
        time.sleep(0.5)
    log("map server %s." % ("up" if up else "did NOT come up in 60s"))
    disp = launch_display()

    # Watch the services; relaunch either if it dies (auto-respawn).
    # The DISPLAY is relaunched ONLY on a crash. A clean exit (code 0 = operator
    # closed it with Alt+F4) stands it down and we do NOT relaunch -- so it never
    # fights a deliberate close. Esc just minimizes (process stays alive -> nothing
    # to do). A crash loop (e.g. a missing WebView2 runtime) is capped: after
    # CRASH_CAP crashes within CRASH_WINDOW we give up and log it loud.
    # A heartbeat line is written every ~30 s so a field death is diagnosable.
    disp_down = False       # True once stood down (clean close) or given up (crash cap)
    crashes = []
    last_hb = 0.0
    while True:
        time.sleep(5)
        try:
            if srv is not None and srv.poll() is not None:
                log("map server stopped - relaunching")
                srv = spawn(pyexe, units, sysfiles, env, "map_server_log.txt")
            if dec is not None and dec.poll() is not None:
                log("decoder stopped - relaunching")
                dec = spawn(pyexe, decoder, sysfiles, env, "decoder_log.txt", *dec_args)
            if disp is not None and not disp_down and disp.poll() is not None:
                rc = disp.returncode
                if rc == 0:
                    log("display closed by operator (exit 0) - standing down, will not relaunch.")
                    disp_down = True
                else:
                    tnow = time.time()
                    crashes.append(tnow)
                    crashes[:] = [t for t in crashes if tnow - t <= CRASH_WINDOW]
                    if len(crashes) > CRASH_CAP:
                        log("display crash-looping (rc=%s, %d in %ds) - GIVING UP, not relaunching; "
                            "check the WebView2 runtime / P25Display.exe."
                            % (rc, len(crashes), int(CRASH_WINDOW)))
                        disp_down = True
                    else:
                        log("display crashed (rc=%s) - relaunching in %ds (%d/%d)."
                            % (rc, int(RESTART_PAUSE), len(crashes), CRASH_CAP))
                        time.sleep(RESTART_PAUSE)
                        disp = launch_display()
        except Exception:
            pass
        now = time.time()
        if now - last_hb >= 30:
            last_hb = now
            try:
                s_ok = (srv is not None and srv.poll() is None)
                d_ok = (dec is not None and dec.poll() is None)
                if disp_down:
                    d_state = "stood down"
                elif disp is not None and disp.poll() is None:
                    d_state = "up"
                else:
                    d_state = "DOWN"
                log("HEARTBEAT  map_server=%s  decoder=%s  display=%s  server_up=%s"
                    % ("up" if s_ok else "DOWN", "up" if d_ok else "DOWN",
                       d_state, server_up()))
            except Exception:
                pass


if __name__ == "__main__":
    main()
