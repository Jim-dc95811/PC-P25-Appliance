#!/usr/bin/env python3
"""
P25 Audio Splitter
------------------
The ONE program that touches the sound card.

It captures the radio's discriminator audio once -- in WASAPI EXCLUSIVE mode, so
nothing else fights for the card and the C4FM stays clean -- and fans IDENTICAL
raw PCM to every TCP client that connects. So the voice decoder (dsd-neo) AND
our P25 map/decoder both read the exact same audio, with nothing installed but
this. (Same fan-out pattern we already use to serve NMEA on :10110, applied to
audio instead.)

  Serves: raw PCM, signed 16-bit little-endian, MONO, 48000 Hz, on tcp 127.0.0.1:7355
  Clients (any number -- read-only fan-out, order doesn't matter):
    - voice:   dsd-fme -f1 -i tcp     (P25 Phase 1; it connects to 127.0.0.1:7355)
    - our map: the P25 decoder connects to 127.0.0.1:7355

dsd-fme's tcp input opens the socket with libsndfile as RAW / PCM_16 / LITTLE-
ENDIAN / 1 channel / 48000 Hz -- byte-for-byte what this serves -- so it reads
the audio straight off the socket with NO virtual audio cable and NO driver.
Our decoder reads the same socket and has zero sound-card code.

Read-only throughout -- the radio is only ever received. Needs: numpy,
sounddevice (the .bat installs them). 48 kHz capture; Windows audio
'enhancements' OFF on the input.

SELF-HEALING (v3.26): the sound card can re-enumerate on its own (a USB nap, a
sleep/wake, RF) -- PortAudio caches the device list at init and the old index
goes invalid (-9996), so a plain reopen reconnects to a dead handle. This
splitter watches the audio FLOW: if no audio arrives for STALL_S seconds (a
healthy capture always delivers open-squelch hiss), it closes the stream,
forces a fresh PortAudio bus scan, re-finds the card BY NAME, and reopens -- no
restart, and both voice and the map come back on their own. Same watchdog that
was proven in the receiver before the audio moved here.
"""
import sys, os, time, socket, threading, queue
import numpy as np

try:
    import sounddevice as sd
except Exception as e:
    print("Could not load sounddevice (%s). Run the .bat (it installs it)." % e)
    sys.exit(1)

RATE = 48000                 # dsd-neo default -s is 48000; our decode wants 48k too
PORT = 7355                  # dsd-neo's default tcp input port
HOST = "127.0.0.1"           # local only (voice + decoder run on this box)
DEV_HINTS = ("blaster", "sb play", "usb audio", "usb-audio", "usb pnp", "ufo", "codec", "line (")
STALL_S = 12                 # healthy capture always delivers hiss; silence this long = dead stream


class PcmServer:
    """One capture in, identical PCM out to every connected client."""
    def __init__(self, host=HOST, port=PORT):
        self.host = host; self.port = port
        self.clients = set(); self.lock = threading.Lock(); self.stop = threading.Event()

    def start(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((self.host, self.port)); s.listen(8)
        except OSError as e:
            print("!! could not open tcp %s:%d (%s) - another splitter already running?"
                  % (self.host, self.port, e))
            raise SystemExit(2)
        self.srv = s
        threading.Thread(target=self._accept, daemon=True).start()
        print("serving PCM  (s16le mono %d Hz)  on tcp %s:%d" % (RATE, self.host, self.port))

    def _accept(self):
        while not self.stop.is_set():
            try:
                c, a = self.srv.accept()
            except OSError:
                return
            c.settimeout(2.0)            # a stuck reader can stall a send at most this long
            with self.lock:
                self.clients.add(c)
            print("   .. client connected from %s  (%d now)" % (a[0], len(self.clients)))

    def send(self, data):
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

    def count(self):
        with self.lock:
            return len(self.clients)


def pick_input(forced=None):
    """Pick the radio input, WASAPI first so exclusive mode can engage."""
    apis = sd.query_hostapis(); devs = sd.query_devices()
    wa = next((i for i, a in enumerate(apis) if "wasapi" in a["name"].lower()), None)
    ins = [(i, d) for i, d in enumerate(devs) if d.get("max_input_channels", 0) > 0]
    ins.sort(key=lambda t: (0 if t[1].get("hostapi") == wa else 1,
                            0 if any(h in t[1]["name"].lower() for h in DEV_HINTS) else 1))
    if forced is not None:
        return forced, devs[forced]["name"]
    for i, d in ins:
        if d.get("hostapi") == wa and any(h in d["name"].lower() for h in DEV_HINTS):
            return i, d["name"]
    for i, d in ins:
        if any(h in d["name"].lower() for h in DEV_HINTS):
            return i, d["name"]
    print("\nAvailable inputs:")
    for i, d in ins:
        print("  [%d] %s  (host=%s)" % (i, d["name"], apis[d["hostapi"]]["name"]))
    while True:
        s = input("Enter the input number the radio is wired to: ").strip()
        if s.isdigit() and int(s) in [i for i, _ in ins]:
            return int(s), devs[int(s)]["name"]
        print("  not a listed number; try again.")


def _resolve_by_name(name, forced):
    """After a bus re-scan the card may have a NEW index -- re-find it BY NAME
    (WASAPI first), never by the old index (the -9996 trap). Non-interactive:
    falls back to the forced index, then a DEV_HINTS match, then best-effort."""
    apis = sd.query_hostapis(); devs = sd.query_devices()
    wa = next((i for i, a in enumerate(apis) if "wasapi" in a["name"].lower()), None)
    ins = [(i, d) for i, d in enumerate(devs) if d.get("max_input_channels", 0) > 0]
    # WASAPI first (then hint) -- same ranking the interactive picker uses, so the
    # NON-interactive boot path (name=None) resolves the card's WASAPI copy, not an
    # MME/DirectSound copy. Exclusive mode can't engage on a non-WASAPI stream and
    # would silently drop to shared (the -9984 trap).
    ins.sort(key=lambda t: (0 if t[1].get("hostapi") == wa else 1,
                            0 if any(h in t[1]["name"].lower() for h in DEV_HINTS) else 1))
    for want_wa in (True, False):                         # exact name, WASAPI copy first
        for i, d in ins:
            if d["name"] == name and (not want_wa or d.get("hostapi") == wa):
                return i, d["name"]
    if forced is not None:
        try: return forced, devs[forced]["name"]
        except Exception: pass
    for i, d in ins:                          # hint match -- WASAPI first (list is sorted)
        if any(h in d["name"].lower() for h in DEV_HINTS):
            return i, d["name"]
    return (ins[0][0], ins[0][1]["name"]) if ins else (None, name)


def main():
    print("=" * 62)
    print("  P25 AUDIO SPLITTER  -  one sound card, identical PCM to all")
    print("=" * 62)
    print("  audio self-healing: on  (re-scans + reopens on a silent card)")
    forced = None; interactive = False
    for a in sys.argv[1:]:
        if a.startswith("--device="):
            forced = int(a.split("=", 1)[1])
        elif a == "--pick":
            interactive = True

    # Bind :7355 FIRST, before touching the sound card -- so the readers (dsd-fme,
    # the map decoder) never race a late bind. The listen socket is up the instant
    # we start; card acquisition below may be slow or need retries.
    srv = PcmServer(); srv.start()

    # Acquire the radio input NON-INTERACTIVELY by default. The appliance boot path
    # has a console but no human to answer a prompt, so an input() there would hang
    # forever (or crash with EOFError) and the splitter would never serve audio.
    # --pick forces the old interactive chooser for a manual console run; --device=N
    # pins an index. If no card is present yet, the supervisor loop below waits and
    # re-scans until one appears (same path as a mid-run card loss).
    if interactive:
        dev, name = pick_input(forced)
    else:
        dev, name = _resolve_by_name(None, forced)
        if dev is None:
            print("  no sound card found yet - will wait and re-scan until one appears.")

    q = queue.Queue(maxsize=4000); drops = {"n": 0}
    last_audio = [time.time()]            # stamped every callback; the watchdog watches this

    def cb(indata, frames, tinfo, status):
        # realtime callback: never block. Exclusive mode delivers native int16;
        # if we ever fall back to float, convert to s16le. Then queue the bytes.
        last_audio[0] = time.time()       # audio is flowing
        m = indata[:, 0]
        if m.dtype != np.int16:
            m = np.clip(m * 32768.0, -32768, 32767).astype(np.int16)
        try:
            q.put_nowait(m.tobytes())
        except queue.Full:
            try: q.get_nowait()
            except queue.Empty: pass
            drops["n"] += 1

    stop = threading.Event()

    def pump():
        last = time.time()
        while not stop.is_set():
            try: b = q.get(timeout=0.5)
            except queue.Empty: b = None
            if b is not None:
                srv.send(b)
            if time.time() - last > 15:
                last = time.time()
                print("   .. capturing - %d client(s)%s"
                      % (srv.count(), ("  [%d drops under load]" % drops["n"]) if drops["n"] else ""))

    threading.Thread(target=pump, daemon=True).start()

    def open_capture(device):
        # EXCLUSIVE: this is the only app on the real card now, so take it clean.
        last_err = None
        for ch in (1, 2):
            try:
                es = sd.WasapiSettings(exclusive=True)
                s = sd.InputStream(device=device, channels=ch, samplerate=RATE, blocksize=0,
                                   dtype="int16", callback=cb, extra_settings=es)
                return s, "EXCLUSIVE %dch" % ch
            except Exception as e:
                last_err = e
        # Surface WHY exclusive failed (never silent again): wrong host-API copy =
        # -9984, unsupported native format = format error, device busy, etc.
        print("   .. exclusive unavailable (%s); using shared mode" % last_err)
        s = sd.InputStream(device=device, channels=1, samplerate=RATE, blocksize=2048,
                           dtype="int16", callback=cb)
        return s, "shared"

    print("\n  Capturing: %s" % name)
    print("  Voice (P25 Phase 1) -- point dsd-fme at it:")
    print("     dsd-fme -f1 -i tcp            (it connects to 127.0.0.1:%d; 48k s16le mono - matches)" % PORT)
    print("  Our P25 decoder connects to 127.0.0.1:%d for the map + who's-talking.\n" % PORT)
    print("  Ctrl+C to stop.\n")

    def _rescan():
        try: sd._terminate(); sd._initialize()      # fresh PortAudio bus scan
        except Exception: pass

    # Self-healing supervisor: keep a live capture open and NEVER exit under the box.
    # EVERY capture-side fault is caught here -- an open failure, a silent/dead card,
    # a card absent at boot, OR an exception thrown while CLOSING a vanished stream
    # (a WASAPI-exclusive device that re-enumerated can raise on __exit__) -- then we
    # re-scan the USB bus, re-find the card by name, and reopen. A backoff caps how
    # fast PortAudio is re-initialised when a card is chronically dead/absent, so a
    # bad card can't churn thousands of re-inits an hour.
    backoff = 3.0
    try:
        while not stop.is_set():
            try:
                if dev is None:                 # no card yet (absent at boot / unplugged)
                    print("   .. waiting for a sound card (re-scan in %ds) ..." % int(backoff))
                    time.sleep(backoff); backoff = min(backoff * 2, 30.0)
                    _rescan(); dev, name = _resolve_by_name(None, forced)
                    if dev is not None:
                        print("   .. found input: %s" % name); backoff = 3.0
                    continue
                try:
                    stream, mode = open_capture(dev)
                except Exception as e:
                    print("   .. could not open capture (%s); re-scanning in %ds" % (e, int(backoff)))
                    time.sleep(backoff); backoff = min(backoff * 2, 30.0)
                    _rescan(); dev, name = _resolve_by_name(name, forced)
                    continue
                backoff = 3.0                    # a good open resets the backoff
                with stream:
                    print("   .. capture: %s mode\n" % mode)
                    last_audio[0] = time.time()
                    while not stop.is_set():
                        time.sleep(0.5)
                        if time.time() - last_audio[0] > STALL_S:
                            print("   !! audio stream went silent (%ds); reopening" % STALL_S)
                            break                # leave the with-block -> closes the stream
                # left the stream (silence): rescan the bus, re-find by name, loop reopens
                _rescan(); dev, name = _resolve_by_name(name, forced)
                print("   .. re-scanned; input: %s" % name)
            except KeyboardInterrupt:
                raise
            except Exception as e:               # closing a dead stream, etc. -- NEVER exit
                print("   !! capture loop error (%s); recovering in %ds" % (e, int(backoff)))
                time.sleep(backoff); backoff = min(backoff * 2, 30.0)
                try:
                    _rescan(); dev, name = _resolve_by_name(name, forced)
                except Exception: pass
    except KeyboardInterrupt:
        print("\nstopped.")
    finally:
        stop.set()


if __name__ == "__main__":
    main()
