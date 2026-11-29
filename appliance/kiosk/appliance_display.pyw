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
"""
import os
import sys
import time
import subprocess
import urllib.request

URL = "http://127.0.0.1:8080/"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0   # CREATE_NO_WINDOW
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def log(msg):
    try:
        print(msg, flush=True)
    except Exception:
        pass


def pick_device():
    """Same choice the receiver's launcher makes: prefer a USB sound card."""
    try:
        import sounddevice as sd
        ins = [(i, d["name"]) for i, d in enumerate(sd.query_devices())
               if d.get("max_input_channels", 0) > 0]
    except Exception:
        return None
    hints = ("blaster", "sb play", "usb audio", "usb-audio", "usb pnp")
    for i, name in ins:
        if any(h in name.lower() for h in hints):
            return i
    return ins[0][0] if ins else None


def spawn(pyexe, script, cwd, env, logname, *args):
    try:
        f = open(os.path.join(cwd, logname), "w", buffering=1,
                 encoding="utf-8", errors="replace")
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


def display_exe():
    """Our lean WebView2 host, looked for next to this script first."""
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "P25Display.exe"),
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


def main():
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

    pkg = os.path.dirname(sysfiles)
    maps = os.path.join(pkg, "Maps")
    try:
        os.makedirs(maps, exist_ok=True)
    except OSError:
        pass
    env = dict(os.environ)
    env.setdefault("LOOKOUT_MAP_ROOTS", maps)

    # Windowless children: pythonw if we can find it, else whatever launched us.
    pyexe = sys.executable
    if os.name == "nt":
        cand = os.path.join(os.path.dirname(pyexe), "pythonw.exe")
        if os.path.isfile(cand):
            pyexe = cand

    dev = pick_device()
    dec_args = ["--serve", "--self-gps"]
    if dev is not None:
        dec_args.append("--device=%d" % dev)

    log("Starting map server ...")
    srv = spawn(pyexe, units, sysfiles, env, "map_server_log.txt")
    log("Starting decoder%s ..." % (" (device %d)" % dev if dev is not None else ""))
    dec = spawn(pyexe, decoder, sysfiles, env, "decoder_log.txt", *dec_args)

    log("Waiting for the map server ...")
    for _ in range(120):
        if server_up():
            break
        time.sleep(0.5)
    launch_display()

    # Watch the services; relaunch either if it dies (auto-respawn). We do NOT
    # relaunch the display, so Alt+F4 / Esc lets you out during testing.
    while True:
        time.sleep(5)
        try:
            if srv is not None and srv.poll() is not None:
                log("map server stopped - relaunching")
                srv = spawn(pyexe, units, sysfiles, env, "map_server_log.txt")
            if dec is not None and dec.poll() is not None:
                log("decoder stopped - relaunching")
                dec = spawn(pyexe, decoder, sysfiles, env, "decoder_log.txt", *dec_args)
        except Exception:
            pass


if __name__ == "__main__":
    main()
