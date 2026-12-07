#!/usr/bin/env python3
"""
Claude McNally's PC P25 Receiver and GPS Map Plotter ("the McNally") -- v3.26.
VOICE-FREE build: decode P25 Tier-1 GPS location LIVE off the air, on a PC, and
plot the fleet on your own offline maps in a browser tab. Voice is dsd-fme's job.

This build does NOT open the sound card. A separate splitter program owns the
card (in WASAPI exclusive) and serves its audio as raw PCM on a TCP socket
(127.0.0.1:7355, s16le mono 48 kHz) to any number of readers -- dsd-fme for the
voice, and THIS decoder for the map. We just read "the arranged audio at the
arranged spot": connect to that socket, decode each GPS report as it keys up --
the exact $G?GGA + $PP25,<unit-id> sentence the fleet transmits -- and serve it.

  --serve [PORT]   re-serve every decoded report as a plain NMEA-over-TCP feed on
                   PORT (default 10110) -- the SAME wire format the BK bridge puts
                   out, so units_kml reads it unchanged.
  --self-gps       fold the PC's own Garmin USB (or a serial NMEA puck) fix into
                   the same feed as the SELF unit "LOOKOUT" (MY POSITION). Needs
                   --serve; no-op if no GPS is present.
  --tap HOST[:PORT] read the audio feed from somewhere other than 127.0.0.1:7355.
  --replay <wav>   decode a recording instead of the live socket (a self-check);
                   combine with --serve to feed a map.

Needs: numpy, scipy (the .bat installs them). No sound-card library -- the
splitter does all audio capture. Read-only throughout -- a radio is never
transmitted to or altered.
"""
import sys, os, time, threading, socket
from datetime import datetime, timezone
import numpy as np

# When the launcher redirects our output to decoder_log.txt, Windows block-buffers
# stdout -- so status lines never reach the log until the buffer fills. Make
# stdout/stderr line-buffered so the log is live.
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(line_buffering=True)
    except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from combo_core import ComboDecoder      # GPS-only decode engine (voice removed)

VERSION = "4.1"                   # McNally PC P25 -- voice-free; reads the splitter's audio socket
RATE = 48000                      # the splitter serves 48 kHz mono; decode at 48 kHz
BLOCK = 2048                      # replay block size
SERVE_PORT = 10110                # standard NMEA-0183-over-TCP port (same as bk_bridge)
LINK_EVERY_S = 5.0                # $PLKT,LINK,UP heartbeat cadence (matches bk_bridge)
SELF_ID = "LOOKOUT"               # map.html centers/colors this id as "MY POSITION"
SELF_EVERY_S = 1.5                # throttle self-position broadcasts
GPS_STALL_S = 15.0                # no self-GPS fix this long -> MY POSITION GPS is lost (alarm)
TAP_HOST = "127.0.0.1"            # the splitter's PCM socket -- "the arranged spot"
TAP_PORT = 7355                   # s16le mono 48k, served to every reader


# ---------------------------------------------------------------------------
# NMEA-over-TCP server: a byte-for-byte drop-in for bk_bridge's :10110 feed.
# Broadcasts each sentence as "<sentence>\r\n" (ASCII) to every connected client
# and emits a $PLKT,LINK,UP heartbeat so units_kml stays out of its link alarm.
# ---------------------------------------------------------------------------
def _nmea_mk(body):
    g = 0
    for c in body: g ^= ord(c)
    return "$%s*%02X" % (body, g)

class NmeaServer:
    def __init__(self, port=SERVE_PORT):
        self.port = port
        self.clients = set()
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.audio_ok = None          # True/False once the feed loop reports; None = not yet (startup grace)
        self.gps_active = False       # True once a self-GPS reader is running (--self-gps)
        self.gps_last_fix = 0.0       # monotonic time of the last good self-GPS fix

    def start(self):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            srv.bind(("0.0.0.0", self.port)); srv.listen(8)
        except OSError as e:
            print("!! could not open the position feed on port %d (%s)." % (self.port, e))
            print("   Another copy of the receiver is probably already running -- close it, then start again.")
            raise SystemExit(2)
        self.srv = srv
        threading.Thread(target=self._accept, daemon=True).start()
        threading.Thread(target=self._heartbeat, daemon=True).start()
        print("serving NMEA on tcp 0.0.0.0:%d  (the map server reads this)" % self.port)

    def _accept(self):
        while not self.stop.is_set():
            try:
                conn, addr = self.srv.accept()
            except OSError:
                if self.stop.is_set():
                    return
                time.sleep(0.2)                 # transient accept error -- keep accepting, never die
                continue
            conn.settimeout(0.5)                # a stuck viewer can stall a broadcast at most this long
            with self.lock:
                self.clients.add(conn)
            print("   .. map/viewer connected from %s  (%d now)" % (addr[0], len(self.clients)))

    def broadcast(self, sentence):
        data = (sentence + "\r\n").encode("ascii", "replace")
        with self.lock:
            cs = list(self.clients)
        for c in cs:
            try:
                c.sendall(data)
            except Exception:
                try: c.close()
                except Exception: pass
                with self.lock:
                    self.clients.discard(c)

    def _heartbeat(self):
        while not self.stop.is_set():
            self.broadcast(_nmea_mk("PLKT,LINK,UP"))
            # Audio-feed health: UP while the splitter feed flows, DOWN when it's lost. None
            # until the first connection, so the map arms that alarm only after it has seen UP.
            if self.audio_ok is not None:
                self.broadcast(_nmea_mk("PLKT,AUDIO,%s" % ("UP" if self.audio_ok else "DOWN")))
            # Self-GPS health: only once a reader is running AND it has produced a fix, so a
            # box with no GPS (or one still cold-starting) never false-alarms.
            if self.gps_active and self.gps_last_fix > 0.0:
                gps_up = (time.monotonic() - self.gps_last_fix) <= GPS_STALL_S
                self.broadcast(_nmea_mk("PLKT,GPS,%s" % ("UP" if gps_up else "DOWN")))
            self.stop.wait(LINK_EVERY_S)


# ---------------------------------------------------------------------------
# MY POSITION: fold the PC's own Garmin USB fix into the SAME :10110 feed as the
# SELF unit, exactly as the box's bridge does. The Garmin reader (garmin_usb.py)
# is a sealed, proven module (Jim's P25 GPS Tracker) -- used untouched. If no
# Garmin / not Windows, this thread just reports unavailable and the map still
# shows the decoded fleet. Read-only: only the standard start/stop-PVT commands.
# ---------------------------------------------------------------------------
def _coords_ok(lat, lon):
    try:
        if lat != lat or lon != lon:            # NaN
            return False
        if abs(lat) < 1e-6 and abs(lon) < 1e-6:  # (0,0)
            return False
        return -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0
    except Exception:
        return False

def _self_gga(lat, lon):
    la, lo = abs(lat), abs(lon)
    lad, lod = int(la), int(lo)
    lam, lom = (la - lad) * 60.0, (lo - lod) * 60.0
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    t = datetime.now(timezone.utc).strftime("%H%M%S.00")
    body = "GPGGA,%s,%02d%08.5f,%s,%03d%08.5f,%s,1,10,0.9,30.0,M,-31.0,M,," % (
        t, lad, lam, ns, lod, lom, ew)
    return _nmea_mk(body)

def _run_garmin(garmin_usb, broadcast_fix):
    """Read the binary Garmin (GPS 18 USB) -- the proven path, logic unchanged.
    Blocks until the unit is lost, then returns so the caller can re-scan."""
    g = garmin_usb.GarminUSB()
    g.open(); g.start_pvt()
    print("   .. MY POSITION: Garmin USB (binary) connected")
    try:
        while True:
            fx = g.read_fix()
            # Jim's correction: trust a fix of 1+ (reject only 0, failed-integrity);
            # a degraded indoor/canopy fix is exactly what a firefighter gets.
            if fx and fx.get("fix", 0) >= 1 and _coords_ok(fx["lat"], fx["lon"]):
                broadcast_fix(fx["lat"], fx["lon"])
    finally:
        try: g.stop_pvt(); g.close()
        except Exception: pass


def _run_serial(nmea_gps, found, broadcast_fix):
    """Read a COM-port NMEA GPS (Garmin 18x PC/LVC, u-blox puck, etc.). Blocks
    until the port is lost, then returns so the caller can re-scan."""
    port, baud = found
    gps = nmea_gps.NmeaGPS(port, baud)
    gps.open()
    print("   .. MY POSITION: serial GPS on %s @ %d baud (NMEA)" % (port, baud))
    try:
        while True:
            fx = gps.read_fix()
            if fx and fx.get("fix", 0) >= 1 and _coords_ok(fx["lat"], fx["lon"]):
                broadcast_fix(fx["lat"], fx["lon"])
            time.sleep(0.2)
    finally:
        gps.close()


def _self_gps_loop(server, serial_hint=None):
    """MY POSITION. Reads the PC's own GPS and folds it into the :10110 feed as the
    SELF unit. Handles BOTH kinds automatically: a binary Garmin (GPS 18 USB) first,
    then any COM-port NMEA GPS (Garmin 18x PC/LVC, u-blox puck). No GPS -> the map
    still shows the decoded fleet, just without MY POSITION."""
    pp = _nmea_mk("PP25,%s," % SELF_ID)         # self unit id, map shows it as MY POSITION
    last = [0.0]

    def broadcast_fix(lat, lon):
        now = time.time()
        server.gps_last_fix = time.monotonic()   # every good fix -> GPS alive (even if the broadcast is throttled)
        if now - last[0] >= SELF_EVERY_S:
            server.broadcast(_self_gga(lat, lon))
            server.broadcast(pp)
            last[0] = now

    try:
        import garmin_usb
    except Exception:
        garmin_usb = None
    try:
        import nmea_gps
    except Exception:
        nmea_gps = None
    if garmin_usb is None and nmea_gps is None:
        print("   .. MY POSITION unavailable (no GPS reader modules)")
        return
    server.gps_active = True          # a reader is present (--self-gps) -> the GPS-lost alarm is armed

    waiting = False
    while True:
        try:
            # 1) Binary Garmin (GPS 18 USB) -- proven path, tried first.
            if garmin_usb is not None:
                try: present = garmin_usb.device_present()
                except Exception: present = False
                if present:
                    _run_garmin(garmin_usb, broadcast_fix)
                    waiting = False
                    continue
            # 2) COM-port NMEA GPS (GPS 18x PC/LVC, u-blox puck) -- sealed reader.
            if nmea_gps is not None:
                found = nmea_gps.find_port(hint=serial_hint)
                if found:
                    _run_serial(nmea_gps, found, broadcast_fix)
                    waiting = False
                    continue
            if not waiting:
                print("   .. MY POSITION: waiting for a GPS (USB Garmin or a COM-port NMEA puck) ...")
                waiting = True
            time.sleep(3.0)
        except Exception as e:
            print("   .. MY POSITION: GPS dropped (%s); re-scanning" % e)
            time.sleep(3.0)


def _make_logger():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    logpath = os.path.join(HERE, "..", "live_nmea_%s.log" % ts)
    lf = open(logpath, "w", buffering=1)
    return lf, logpath


def _make_combo(rate, server, on_report, on_status):
    """ComboDecoder wired for the voice-free PC P25: GPS reports only.
      GPS report -> on_report (serves :10110 / logs)
    No speaker, no voice -- dsd-fme owns the audio."""
    return ComboDecoder(rate, on_report=on_report, on_status=on_status)


def run_socket(server, host=TAP_HOST, port=TAP_PORT):
    """Voice-free PC P25: read the splitter's PCM feed (s16le mono 48k) from the
    socket and decode GPS from it. The PC P25 never opens the sound card -- the
    splitter owns the card and serves the audio here. Reconnects if the feed drops
    or hasn't started yet."""
    lf, logpath = _make_logger()
    lf.write("# P25 OTA GPS live decode (audio socket %s:%d)  started %s\n"
             % (host, port, datetime.now().isoformat(timespec="milliseconds")))
    state = {"n": 0}

    def on_report(gga, pp, t_wall):
        state["n"] += 1
        stamp = datetime.fromtimestamp(t_wall).strftime("%H:%M:%S")
        iso = datetime.fromtimestamp(t_wall).isoformat(timespec="milliseconds")
        print("  [%s]  %s   %s" % (stamp, gga, pp or ""))
        lf.write("%s  %s\n" % (iso, gga))
        if pp: lf.write("%s  %s\n" % (iso, pp))
        if server:
            server.broadcast(gga)
            if pp: server.broadcast(pp)

    dec = _make_combo(RATE, server, on_report, lambda m: print("   .. %s" % m))

    print("Claude McNally's PC P25 Receiver (OTA decode) v%s" % VERSION)
    print("reading the audio feed at tcp %s:%d  (the splitter serves it)" % (host, port))
    print("log: %s" % os.path.abspath(logpath))
    print("waiting for GPS bursts ... (Ctrl+C to stop)\n")

    stop = threading.Event()
    last_status = {"t": time.time()}
    rem = b""   # leftover odd byte carried between reads (16-bit samples)
    try:
        while not stop.is_set():
            try:
                s = socket.create_connection((host, port), timeout=5)
            except Exception as e:
                if server is not None: server.audio_ok = False
                print("   .. waiting for the audio feed on %s:%d (%s) ..." % (host, port, e))
                time.sleep(3.0); continue
            print("   .. connected to the audio feed  (%s:%d)" % (host, port))
            if server is not None: server.audio_ok = True
            dec.reset()                       # drop stale gate state from a prior connection
            s.settimeout(1.0)
            last_rx = time.time()             # silent-feed watchdog: catch a splitter that's alive but mute
            try:
                while not stop.is_set():
                    try:
                        b = s.recv(16384)
                    except socket.timeout:
                        if time.time() - last_rx > 12.0:
                            print("   .. audio feed silent for 12s (splitter mute?) - reconnecting")
                            break             # connected but no bytes -> force a reconnect, mark feed down
                        continue
                    if not b:
                        break                 # feed closed by the splitter
                    last_rx = time.time()     # bytes are flowing
                    rem += b
                    n = len(rem) // 2
                    if n:
                        a = np.frombuffer(rem[:n * 2], dtype="<i2").astype(np.float32) * (1.0 / 32768.0)
                        rem = rem[n * 2:]
                        try:
                            dec.feed(a)       # per-block isolation: a bad block never kills the loop
                        except Exception as e:
                            print("   .. decode hiccup (%s) - skipped, still listening" % e)
                    if time.time() - last_status["t"] > 30:
                        last_status["t"] = time.time()
                        print("   .. listening (%d report%s so far)"
                              % (state["n"], "" if state["n"] == 1 else "s"))
            finally:
                try: s.close()
                except Exception: pass
            if server is not None: server.audio_ok = False
            print("   .. audio feed closed; reconnecting ...")
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\nstopping ...")
    finally:
        stop.set()
        try: lf.close()
        except Exception: pass
        print("stopped. %d report%s decoded. log: %s"
              % (state["n"], "" if state["n"] == 1 else "s", os.path.abspath(logpath)))


def run_replay(wavpath, server):
    import wave
    w = wave.open(wavpath, "rb"); rate = w.getframerate(); nch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float) / 32768.0
    w.close()
    if nch > 1: x = x[::nch]
    lf, logpath = _make_logger()
    lf.write("# P25 OTA GPS live decode (REPLAY of %s)  %s\n"
             % (os.path.basename(wavpath), datetime.now().isoformat(timespec="milliseconds")))
    state = {"n": 0}
    def on_report(gga, pp, t_wall):
        state["n"] += 1
        print("  report %2d:  %s   %s" % (state["n"], gga, pp or ""))
        lf.write("%s\n" % gga)
        if pp: lf.write("%s\n" % pp)
        if server:
            server.broadcast(gga)
            if pp: server.broadcast(pp)
    dec = _make_combo(rate, server, on_report, lambda m: print("   .. %s" % m))
    print("Claude McNally's PC P25 Receiver (OTA decode) v%s  --  REPLAY mode" % VERSION)
    print("file: %s  (%d Hz, %.1fs)\n" % (os.path.basename(wavpath), rate, len(x) / rate))
    if server: time.sleep(2.0)          # let a viewer connect before we broadcast
    for s in range(0, len(x), BLOCK):
        dec.feed(x[s:s + BLOCK])
    dec.flush()
    lf.close()
    print("\n%d report%s decoded. log: %s" % (state["n"], "" if state["n"] == 1 else "s", os.path.abspath(logpath)))
    if server:
        print("feed staying up (heartbeat) for viewers; Ctrl+C to stop.")
        try:
            while True: time.sleep(0.5)
        except KeyboardInterrupt:
            print("\nstopping ...")


def _badge():
    print("=" * 60)
    print("  Claude McNally's PC P25 Receiver & GPS Map Plotter   v%s" % VERSION)
    print("  P25 location, off the air . your own offline maps . no cloud")
    print("  an original, built by Claude McNally  -  'the McNally'")
    print("=" * 60)


def main():
    _badge()
    args = sys.argv[1:]
    serve = "--serve" in args
    port = SERVE_PORT
    if serve:
        i = args.index("--serve")
        if i + 1 < len(args) and args[i + 1].isdigit():
            port = int(args[i + 1])
    server = None
    if serve:
        server = NmeaServer(port); server.start()
        if "--self-gps" in args:
            hint = None                       # optional --gps-serial COMx[:baud] override
            if "--gps-serial" in args:
                j = args.index("--gps-serial")
                if j + 1 < len(args):
                    hint = args[j + 1]
            threading.Thread(target=_self_gps_loop, args=(server, hint), daemon=True).start()
    # optional --tap HOST[:PORT] override for the audio feed (default 127.0.0.1:7355)
    thost, tport = TAP_HOST, TAP_PORT
    if "--tap" in args:
        k = args.index("--tap")
        if k + 1 < len(args):
            hp = args[k + 1].split(":")
            thost = hp[0] or TAP_HOST
            if len(hp) > 1 and hp[1].isdigit(): tport = int(hp[1])
    # replay if a wav was given (--replay <wav> or a bare .wav arg)
    wav = None
    for i, a in enumerate(args):
        if a == "--replay" and i + 1 < len(args): wav = args[i + 1]
        elif a.lower().endswith(".wav"): wav = a
    if wav:
        if not os.path.isfile(wav):
            print("File not found: %s" % wav); sys.exit(1)
        return run_replay(wav, server)
    return run_socket(server, thost, tport)


if __name__ == "__main__":
    main()
