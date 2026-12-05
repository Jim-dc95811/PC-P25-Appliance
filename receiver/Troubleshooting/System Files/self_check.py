#!/usr/bin/env python3
"""
Claude McNally's PC P25 Receiver -- Self-Check.  (v3.25: de-audio / splitter)

Walks the whole chain and prints one line per piece: [PASS] / [WARN] / [FAIL],
each with a one-line fix. At the end it says whether you're ready to run.

ARCHITECTURE (so the checks make sense): the receiver no longer opens the sound
card. One SPLITTER program owns the card (WASAPI exclusive) and serves its audio
on 127.0.0.1:7355; dsd-fme reads that socket for VOICE, and the PC P25 receiver
reads the same socket for GPS + the map. So this check looks at all three.

What it inspects, in order:
  1. Python version
  2. The package files -- the receiver (System Files) AND the bundled splitter +
     dsd-fme (the "P25 Voice Receiver" folder)
  3. The libraries -- the core four (numpy + scipy + pyserial for the
     receiver/decoder, numpy + sounddevice for the splitter) AND the three the
     directions feature needs (opencv-python + pillow + pyvalhalla)
  4. Internet -- only matters for the ONE-TIME library install; offers to fetch
     what's missing (online) or warns you can't (offline)
  5. The decode engine imports cleanly
  6. Audio in -- takes a 1-second listen on the card the SPLITTER will open and
     reports the level (open-squelch hiss ~60% peak; silent = cable, clip = hot).
     RUN THIS WITH THE RECEIVER STOPPED -- while it runs the splitter holds the
     card exclusive, so this probe can't open it.
  7. GPS -- serial COM ports and/or a Garmin USB puck (optional, for MY POSITION)
  8. The three network ports (8080 map / 10110 feed / 7355 splitter audio)

Pure-ish: only uses the package's own libraries, nothing extra to install.
Runs on the operator's PC; the audio/GPS lines need Windows + the real gear.
"""

import sys, os, socket, subprocess
from pathlib import Path

VERSION = "1.4"

# ---- where things are -------------------------------------------------------
HERE      = Path(__file__).resolve().parent          # Troubleshooting/System Files
PKG_ROOT  = HERE.parents[1]                           # the receiver package root
ENGINE    = PKG_ROOT / "System Files"                 # the receiver's own files
VOICE     = PKG_ROOT / "P25 Voice Receiver"           # the bundled splitter + dsd-fme
START_BAT = "Start Claude McNally P25 Receiver.bat"

# The files the DE-AUDIO receiver actually uses (voice files are gone from the
# decode path -- dsd-fme does voice now, so they aren't required here).
REQUIRED_FILES = [
    "traveler_pc.py", "traveler_launch.pyw", "live_core.py", "combo_core.py",
    "frontend.py", "fsk4_demod.py", "framer.py", "pdu_blocks.py", "bch_nid.py",
    "fsk4_taps.npy", "garmin_usb.py", "nmea_gps.py", "units_kml.py",
    "pick_maps.py", "qr_svg.py", "map.html", "leaflet.js", "leaflet.css",
]
# the bundled voice path (splitter owns the card + serves :7355; dsd-fme = voice)
VOICE_FILES = [
    VOICE / "System Files" / "splitter.py",
    VOICE / "System Files" / "Start Splitter.bat",
    VOICE / "dsd-fme-portable" / "start-dsd-fme.bat",
]
# import-name -> pip-name.  CORE = receiver + splitter (map / GPS / voice);
# DIR = the directions feature (QR reader + offline routing).  The package's
# Start bat installs all of these on first run.
CORE_LIBS = {"numpy": "numpy", "scipy": "scipy",
             "sounddevice": "sounddevice", "serial": "pyserial"}
DIR_LIBS  = {"cv2": "opencv-python", "PIL": "pillow", "valhalla": "pyvalhalla==3.9.3"}
LIBS = {**CORE_LIBS, **DIR_LIBS}   # the full set, for the install offer
PORTS = [(8080, "map page"), (10110, "unit feed"), (7355, "splitter audio")]
DEV_HINTS = ("ufo", "blaster", "sb play", "usb audio", "usb-audio", "usb pnp", "codec", "line (")

# ---- reporting --------------------------------------------------------------
_counts = {"PASS": 0, "WARN": 0, "FAIL": 0}
def say(level, label, detail=""):
    _counts[level] = _counts.get(level, 0) + 1
    tag = {"PASS": "[ PASS ]", "WARN": "[ WARN ]", "FAIL": "[ FAIL ]", "INFO": "[ INFO ]"}[level]
    line = "%s  %s" % (tag, label)
    print(line)
    if detail:
        for d in detail.split("\n"):
            print("          %s" % d)

def rule():  print("-" * 64)

# ---- 1. Python --------------------------------------------------------------
def check_python():
    v = sys.version_info
    vs = "%d.%d.%d" % (v.major, v.minor, v.micro)
    if v.major == 3 and v.minor >= 8:
        say("PASS", "Python %s" % vs)
    elif v.major == 3:
        say("WARN", "Python %s" % vs, "Older than 3.8 -- usually fine, but 3.8+ is recommended.")
    else:
        say("FAIL", "Python %s" % vs, "Install Python 3 from python.org (tick 'Add python.exe to PATH').")

# ---- 2. Package files -------------------------------------------------------
def check_files():
    # the receiver's own files
    if not ENGINE.is_dir():
        say("FAIL", "Receiver files", "Can't find the 'System Files' folder next to this package.\n"
            "Keep the Troubleshooting folder INSIDE the receiver folder.")
    else:
        missing = [f for f in REQUIRED_FILES if not (ENGINE / f).is_file()]
        bat_ok  = (PKG_ROOT / START_BAT).is_file()
        if not missing and bat_ok:
            say("PASS", "Receiver files (all %d present)" % (len(REQUIRED_FILES) + 1))
        else:
            d = []
            if missing: d.append("Missing from System Files: " + ", ".join(missing))
            if not bat_ok: d.append("Missing: " + START_BAT)
            d.append("Re-extract the whole folder; don't move files out.")
            say("FAIL", "Receiver files", "\n".join(d))

    # the bundled splitter + dsd-fme (needed for the audio feed + voice)
    if not VOICE.is_dir():
        say("FAIL", "Voice/splitter files",
            "The 'P25 Voice Receiver' folder is missing from the package.\n"
            "Without it there's no audio feed on :7355 (dead map) and no voice.")
        return
    vmissing = [p for p in VOICE_FILES if not p.is_file()]
    if not vmissing:
        say("PASS", "Splitter + dsd-fme present (P25 Voice Receiver)")
    else:
        say("FAIL", "Voice/splitter files",
            "Missing:\n  " + "\n  ".join(str(p.relative_to(PKG_ROOT)) for p in vmissing)
            + "\nRe-extract the whole folder (dsd-fme-portable is large -- make sure it copied).")

# ---- 3 + 4. Libraries and internet (with offer-to-install) ------------------
def _have(mod):
    try:
        __import__(mod); return True
    except Exception:
        return False

def _online(host="pypi.org", port=443, timeout=4):
    try:
        socket.create_connection((host, port), timeout=timeout).close()
        return True
    except OSError:
        return False

def check_libs_and_internet():
    core_missing = [m for m in CORE_LIBS if not _have(m)]
    dir_missing  = [m for m in DIR_LIBS if not _have(m)]
    missing = core_missing + dir_missing
    online = _online()
    if not missing:
        say("PASS", "Libraries (all 7 present)",
            "core: numpy, scipy, sounddevice, pyserial  (receiver + splitter)\n"
            "directions: opencv-python, pillow, pyvalhalla  (QR reader + routing).")
        say("INFO", "Internet: " + ("connected" if online else "offline"),
            "Not needed -- everything's installed; the package runs fully offline.")
        return
    # something's missing -> this is the thing that bites people
    if core_missing:
        say("WARN", "Core libraries missing: " + ", ".join(CORE_LIBS[m] for m in core_missing),
            "The map / GPS / voice won't run until these install.")
    if dir_missing:
        say("WARN", "Directions libraries missing: " + ", ".join(DIR_LIBS[m] for m in dir_missing),
            "Map/GPS/voice are fine, but the QR DIRECTIONS feature won't run until\n"
            "these install.")
    pip_names = [LIBS[m] for m in missing]
    if not online:
        say("FAIL", "Internet: offline -- can't install the missing libraries",
            "The first run needs the internet ONCE to fetch these; after that it's\n"
            "fully offline. Connect to any network, then run this check again.")
        return
    say("INFO", "Internet: connected")
    try:
        ans = input("          Install the missing libraries now? [Y/n] ").strip().lower()
    except EOFError:
        ans = "n"
    if ans in ("", "y", "yes"):
        print("          installing: %s ..." % " ".join(pip_names))
        rc = subprocess.call([sys.executable, "-m", "pip", "install", *pip_names])
        still = [LIBS[m] for m in missing if not _have(m)]
        if rc == 0 and not still:
            say("PASS", "Libraries installed")
        else:
            say("FAIL", "Install did not complete",
                "Still missing: %s\nTry from a command window: pip install %s"
                % (", ".join(still) or "(unknown)", " ".join(pip_names)))
    else:
        say("WARN", "Skipped the install",
            "Install later with:  pip install %s" % " ".join(pip_names))

# ---- 5. Decode engine imports ----------------------------------------------
def check_engine():
    if not _have("numpy") or not _have("scipy"):
        say("WARN", "Decode engine", "Skipped -- install numpy + scipy first (above), then re-run.")
        return
    sys.path.insert(0, str(ENGINE))
    try:
        import frontend, fsk4_demod, framer, pdu_blocks, bch_nid, live_core, combo_core  # noqa
        say("PASS", "Decode engine imports clean")
    except Exception as e:
        say("FAIL", "Decode engine import error",
            "%s\nA file may be missing or corrupted -- re-extract the package." % e)
    finally:
        try: sys.path.remove(str(ENGINE))
        except ValueError: pass

# ---- 6. Audio: one live listen (the card the SPLITTER opens) -----------------
def _pick_input(sd, devs):
    """Return (dev_index, name, hostapi_name). Prefer the WASAPI copy of the
    hinted card -- WASAPI exclusive only engages on the device's WASAPI entry,
    not its MME/DirectSound copy (which enumerate first and match the name too)."""
    try:
        apis = sd.query_hostapis()
    except Exception:
        apis = []
    wasapi = next((i for i, a in enumerate(apis) if "wasapi" in a["name"].lower()), None)
    def hinted(d): return d.get("max_input_channels", 0) > 0 and \
        any(h in d["name"].lower() for h in DEV_HINTS)
    # 1) WASAPI copy of a hinted card
    if wasapi is not None:
        for i, d in enumerate(devs):
            if d.get("hostapi") == wasapi and hinted(d):
                return i, d["name"], apis[wasapi]["name"]
    # 2) any hinted input
    for i, d in enumerate(devs):
        if hinted(d):
            api = apis[d["hostapi"]]["name"] if apis and d.get("hostapi") is not None else "?"
            return i, d["name"], api
    # 3) first input of any kind
    for i, d in enumerate(devs):
        if d.get("max_input_channels", 0) > 0:
            api = apis[d["hostapi"]]["name"] if apis and d.get("hostapi") is not None else "?"
            return i, d["name"], api
    return None, None, None

def check_audio():
    if not _have("sounddevice") or not _have("numpy"):
        say("WARN", "Audio input", "Skipped -- install the libraries first (above), then re-run.")
        return
    import numpy as np, sounddevice as sd
    try:
        devs = sd.query_devices()
    except Exception as e:
        say("FAIL", "Audio input", "Can't list sound devices (%s)." % e); return
    dev, name, api = _pick_input(sd, devs)
    if dev is None:
        say("FAIL", "Audio input", "No recording device found. Plug in the USB sound card.")
        return
    rate = 48000
    try:
        rate = int(devs[dev].get("default_samplerate") or 48000)
    except Exception:
        pass
    frames = int(rate * 1.0)
    excl_err = None

    # Try EXCLUSIVE on the WASAPI device, probing the exact format it supports
    # (exclusive does no resampling, so rate/channels/dtype must match exactly).
    def _try_exclusive():
        nonlocal excl_err
        if "wasapi" not in (api or "").lower():
            excl_err = "device isn't the WASAPI entry (%s); exclusive can't apply there" % api
            return None, None
        for ch in (1, 2):
            try:
                es = sd.WasapiSettings(exclusive=True)
                rec = sd.rec(frames, samplerate=rate, channels=ch, dtype="int16",
                             device=dev, extra_settings=es)
                sd.wait()
                return rec.astype(np.float32) / 32768.0, ch
            except Exception as e:
                excl_err = "%s" % e
        return None, None

    def _shared():
        rec = sd.rec(frames, samplerate=rate, channels=1, dtype="float32", device=dev)
        sd.wait(); return rec

    x, ch = _try_exclusive()
    if x is not None:
        mode = "EXCLUSIVE %dch @ %dHz" % (ch, rate)
    else:
        mode = "shared"
        try:
            x = _shared()
        except Exception as e:
            say("FAIL", "Audio input",
                "Could not open '%s' (%s).\nIf the receiver/splitter is RUNNING it holds the\n"
                "card exclusive -- stop it, then run this check." % (name, e)); return

    x = np.nan_to_num(x)
    if x.ndim > 1:                       # stereo exclusive -> fold to mono for the level
        x = x.mean(axis=1)
    x = x.ravel()
    peak = float(np.max(np.abs(x))) * 100.0
    rms  = float(np.sqrt(np.mean(x * x))) * 100.0
    where = "%s  [%s]  (host: %s)" % (name, mode, api)
    lvl = "peak %.0f%% / rms %.0f%%" % (peak, rms)
    where += "\nThis is the card the SPLITTER opens to serve :7355."
    # note explaining the mode we landed in
    if mode.startswith("EXCLUSIVE"):
        mnote = "\nExclusive mode engaged -- Windows is out of the audio path. Ideal."
    else:
        mnote = ("\nRunning in SHARED mode. Why: %s.\n"
                 "Shared still decodes fine (level doesn't change the decode). The splitter\n"
                 "opens the card's *WASAPI* entry for exclusive; tell Claude what this reports."
                 % (excl_err or "exclusive open was refused"))

    if peak < 3:
        say("FAIL", "Audio input -- silent (%s)" % lvl,
            "%s\nNo audio reaching the card. Check the detector-audio cable and that\n"
            "this card is the input; confirm the radio is on and squelch is open." % where)
    elif peak > 97:
        say("WARN", "Audio input -- clipping (%s)" % lvl,
            "%s\nLevel's too hot. Turn the input down (and mic boost off). Decode still\n"
            "works until it actually clips, but give it headroom.%s" % (where, mnote))
    else:
        say("PASS", "Audio input -- hearing audio (%s)" % lvl,
            "%s\nOpen-squelch hiss normally reads ~55-65%% peak, so this is the radio's\n"
            "noise floor coming through. Good.%s" % (where, mnote))

# ---- 7. GPS (optional) ------------------------------------------------------
def check_gps():
    found = []
    # serial COM ports
    if _have("serial"):
        try:
            from serial.tools import list_ports
            ports = list(list_ports.comports())
            if ports:
                found.append("serial COM ports: " + ", ".join(p.device for p in ports))
        except Exception:
            pass
    # Garmin USB puck
    try:
        sys.path.insert(0, str(ENGINE))
        import garmin_usb
        fn = getattr(garmin_usb, "device_present", None)
        if callable(fn) and fn():
            found.append("Garmin USB GPS: present")
    except Exception:
        pass
    finally:
        try: sys.path.remove(str(ENGINE))
        except ValueError: pass
    if found:
        say("PASS", "GPS (MY POSITION)", "\n".join(found))
    else:
        say("INFO", "GPS (MY POSITION): none detected",
            "Optional -- the fleet still plots without it. Plug in a Garmin USB or a\n"
            "serial NMEA puck for your own 'you are here' dot.")

# ---- 8. Ports ---------------------------------------------------------------
def check_ports():
    busy = []
    for port, what in PORTS:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
        except OSError:
            busy.append("%d (%s)" % (port, what))
        finally:
            s.close()
    if not busy:
        say("PASS", "Network ports 8080 / 10110 / 7355 free")
    else:
        say("WARN", "Network ports in use: " + ", ".join(busy),
            "The receiver (or the splitter on :7355) may already be running, or another\n"
            "app has the port. Close the other copy (or reboot) before starting it.")

# ---- run --------------------------------------------------------------------
# ---- directions: route_engine + pyvalhalla + the tiles, and the QR reader -----
def check_directions():
    """One probe covers the three ways directions dies: route_engine.py missing,
    pyvalhalla not installed, or no Valhalla tiles. Plus the QR reader script."""
    qr = PKG_ROOT / "QR Directions" / "GMDS_QR_Receiver_v1_0_1_Gold_Hotfix.py"
    if qr.is_file():
        say("PASS", "QR directions reader present")
    else:
        say("FAIL", "QR directions reader MISSING",
            "The 'QR Directions' folder/script didn't copy -- dispatch-QR scanning\n"
            "won't work. Re-extract the whole package.")
    if not (ENGINE / "route_engine.py").is_file():
        say("FAIL", "Directions: route_engine.py missing",
            "The map server can't route without it. Re-extract the package.")
        return
    sys.path.insert(0, str(ENGINE))
    try:
        import route_engine
        re = route_engine.RouteEngine()
        if getattr(re, "available", False):
            say("PASS", "Offline routing ready", "tiles via %s" % re.config_path)
        else:
            say("WARN", "Directions routing is OFF",
                "%s\nThe map / GPS / voice run fine, but turn-by-turn won't draw.\n"
                "Fix (needs the internet once + a USB copy): pip install pyvalhalla==3.9.3,\n"
                "and copy the Valhalla tiles to C:\\valhalla_data." % getattr(re, "_err", "unknown"))
    except Exception as e:
        say("WARN", "Directions routing probe failed", str(e))
    finally:
        try: sys.path.remove(str(ENGINE))
        except ValueError: pass

# ---- WebView2 Runtime: the full-screen display needs it (silent breaker) -------
def check_webview2():
    """P25Display.exe (the full-screen map) needs the Edge WebView2 Runtime; a
    fresh Win10 often lacks it and the display comes up BLANK with no error."""
    GUID = r"{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
    try:
        import winreg
    except Exception:
        say("INFO", "WebView2 Runtime", "Can't check here (not Windows)."); return
    probes = (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\%s" % GUID),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\EdgeUpdate\Clients\%s" % GUID),
        (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\EdgeUpdate\Clients\%s" % GUID),
    )
    for hive, sub in probes:
        try:
            with winreg.OpenKey(hive, sub) as k:
                pv, _ = winreg.QueryValueEx(k, "pv")
                if pv and pv != "0.0.0.0":
                    say("PASS", "WebView2 Runtime present", "version %s" % pv); return
        except OSError:
            pass
    say("FAIL", "WebView2 Runtime NOT found",
        "The full-screen map display needs it, and a fresh Win10 often lacks it --\n"
        "the display comes up BLANK with no error. Install it while ONLINE\n"
        "(go.microsoft.com/fwlink/p/?LinkId=2124703) BEFORE you freeze the box.")

def main():
    print("=" * 64)
    print("  Claude McNally's PC P25 Receiver -- Self-Check   v%s" % VERSION)
    print("=" * 64)
    print("  Package: %s" % PKG_ROOT)
    rule()
    for fn in (check_python, check_files, check_libs_and_internet,
               check_engine, check_directions, check_webview2,
               check_audio, check_gps, check_ports):
        try:
            fn()
        except Exception as e:
            say("FAIL", fn.__name__ + " crashed", str(e))
        rule()
    p, w, f = _counts["PASS"], _counts["WARN"], _counts["FAIL"]
    print("  Results: %d pass, %d warn, %d fail" % (p, w, f))
    if f == 0 and w == 0:
        print("  >>> All clear -- ready to run. Start the receiver with its .bat.")
    elif f == 0:
        print("  >>> Ready to run; the warnings above are worth a look.")
    else:
        print("  >>> %d issue(s) to fix above before it will run." % f)
    print("=" * 64)

if __name__ == "__main__":
    main()
