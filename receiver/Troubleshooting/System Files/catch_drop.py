#!/usr/bin/env python3
"""
Catch the drop -- run this the MOMENT the receiver is in a failed state
(radio IDs gone; MY POSITION may still be fine) and BEFORE you restart it.

It is passive -- it only reads -- so it won't disturb the running stack.

DE-AUDIO note (v3.25): the receiver no longer owns the sound card. The SPLITTER
does, and serves the audio on 127.0.0.1:7355; the decoder reads :7355 for GPS,
dsd-fme reads it for voice. So a new failure mode is "the splitter died": :7355
goes dead -> the decoder waits -> no radio $PP25 units on :10110, while MY
POSITION (GGA from your GPS) keeps flowing. That is why we now check :7355 too.

It captures, in one shot: which python processes are alive; whether the four
ports are serving (incl. :7355 the splitter feed); 20 seconds of the live :10110
feed (GPS flowing vs radio units absent); the tail of decoder_log.txt; and the
orchestrator's HEARTBEAT line (splitter_feed / map_server / decoder / display).
Writes a drop_report_*.txt next to itself -- send that to Claude.
"""
import os, socket, time, subprocess
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
PKG  = HERE.parents[1]

# the decoder log (written in the receiver's System Files)
LOG = None
for p in (PKG / "System Files" / "decoder_log.txt", HERE / "decoder_log.txt"):
    if p.exists():
        LOG = p; break

# the orchestrator log -- when installed as the appliance it lives in
# %LOCALAPPDATA%\P25Appliance; its HEARTBEAT line carries splitter_feed state.
ORCH = None
for p in (Path(os.path.expandvars(r"%LOCALAPPDATA%")) / "P25Appliance" / "orchestrator_log.txt",
          PKG / "Appliance Autostart" / "orchestrator_log.txt"):
    try:
        if p.exists():
            ORCH = p; break
    except Exception:
        pass

out = []
def w(s): out.append(str(s)); print(s)

w("=" * 62)
w("  CATCH THE DROP   %s" % datetime.now().isoformat(timespec="seconds"))
w("=" * 62)

# 1) python processes -- which script, started when
w("\n--- python processes (script + start time) ---")
try:
    r = subprocess.run(["wmic", "process", "where",
                        "name='pythonw.exe' or name='python.exe'",
                        "get", "ProcessId,CreationDate,CommandLine", "/format:list"],
                       capture_output=True, text=True, timeout=15)
    txt = "\n".join(l for l in r.stdout.splitlines() if l.strip())
    w(txt or "  (no python processes found -- the receiver isn't running!)")
except Exception as e:
    w("  wmic failed (%s); trying tasklist" % e)
    try:
        r = subprocess.run(["tasklist", "/fi", "imagename eq pythonw.exe"],
                           capture_output=True, text=True, timeout=10)
        w(r.stdout.strip())
    except Exception as e2:
        w("  tasklist failed (%s)" % e2)

# 2) are the ports serving?  (7355 = the splitter feed; the de-audio addition)
w("\n--- ports ---")
for port, what in ((7355, "splitter feed"), (10110, "unit feed"), (8080, "map")):
    s = socket.socket(); s.settimeout(1.5)
    try:
        s.connect(("127.0.0.1", port)); w("  :%-5d %-13s OPEN" % (port, what))
    except Exception as e:
        w("  :%-5d %-13s NOT reachable (%s)" % (port, what, e))
    finally:
        s.close()
w("  >> :7355 NOT reachable == the SPLITTER died (the audio feed is gone). That is")
w("     the de-audio drop: restart fixes it; a self-healing splitter is the real fix.")

# 3) sniff :10110 for 20 s -- GPS vs radio-unit sentences (the key evidence)
w("\n--- :10110 feed, 20 s live  (key up a radio during this!) ---")
try:
    s = socket.socket(); s.settimeout(21); s.connect(("127.0.0.1", 10110))
    buf = b""; t0 = time.time(); gga = radio = other = 0; sample = []
    while time.time() - t0 < 20:
        try: d = s.recv(4096)
        except socket.timeout: break
        if not d: break
        buf += d
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            ln = line.decode("ascii", "replace").strip()
            if not ln: continue
            if ln.startswith("$PP25"): radio += 1
            elif "GGA" in ln: gga += 1
            else: other += 1
            if len(sample) < 14: sample.append(ln)
    s.close()
    w("  GPS/GGA sentences: %d    radio $PP25 units: %d    other: %d" % (gga, radio, other))
    w("  >> MY POSITION alive = GGA > 0 ; radio decode alive = $PP25 > 0 while a unit keys up.")
    w("  >> GGA flowing but $PP25 = 0 (with a radio transmitting) == the drop, confirmed.")
    for ln in sample: w("     " + ln)
except Exception as e:
    w("  feed sniff failed (%s)  -- if the feed port is dead, the whole process may have exited" % e)

# 4) decoder log tail + heartbeat state
w("\n--- decoder_log.txt (last 25 lines) ---")
if LOG:
    w("  file: %s" % LOG)
    try:
        lines = LOG.read_text(errors="replace").splitlines()
        for ln in lines[-25:]: w("  " + ln)
        hb = [l for l in lines if "listening (" in l]
        if hb: w("\n  last heartbeat line: %s" % hb[-1].strip())
        w("  >> 'waiting for the audio feed' = the splitter isn't serving :7355 (splitter down).")
        w("  >> heartbeat printing but report-count frozen = decoder alive, no GPS bursts arriving.")
    except Exception as e:
        w("  read failed (%s)" % e)
else:
    w("  decoder_log.txt not found -- keep this Troubleshooting folder INSIDE the receiver folder,")
    w("  or (appliance) look in %LOCALAPPDATA%\\P25Appliance for the installed copy's logs.")

# 5) orchestrator HEARTBEAT -- the one line that names what's down (appliance boot)
w("\n--- orchestrator_log.txt (HEARTBEAT: splitter_feed / map_server / decoder / display) ---")
if ORCH:
    w("  file: %s" % ORCH)
    try:
        olines = ORCH.read_text(errors="replace").splitlines()
        hb = [l for l in olines if "HEARTBEAT" in l]
        if hb:
            for ln in hb[-3:]: w("  " + ln.strip())
            w("  >> splitter_feed=DOWN here pinpoints the splitter as the failure.")
        else:
            for ln in olines[-15:]: w("  " + ln)
    except Exception as e:
        w("  read failed (%s)" % e)
else:
    w("  (no orchestrator_log.txt -- only present when installed as the appliance autostart.)")

rep = HERE / ("drop_report_%s.txt" % datetime.now().strftime("%Y%m%d_%H%M%S"))
try:
    rep.write_text("\n".join(out), encoding="utf-8")
    w("\nSaved report: %s" % rep)
    w("Send that file to Claude, THEN restart the stack.")
except Exception as e:
    w("\n(could not save the report: %s -- copy the text above instead)" % e)
