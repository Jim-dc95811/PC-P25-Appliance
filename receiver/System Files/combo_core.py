"""
combo_core.py  -  THE COMBO PLATTER engine: one keyed stream, two layers.

STORE-AND-FORWARD (v3.23). Two rooms, so the ear never goes deaf:

  ROOM 1 (capture)  -  feed() runs the band-ratio gate on the live audio. It
      captures a WHOLE keyed transmission (onset -> de-key) and, the instant the
      radio un-keys, hands the stored clip to Room 2 and is immediately free for
      the next call. It never does the heavy decode itself.
  ROOM 2 (decode)   -  a separate thread pulls each stored clip and routes it:
        * a short GPS data burst -> on_report(gga, pp25, t)        [position]
        * a voice transmission   -> on_speaker(unit_id, tgid, nac) [CURRENT SPEAKER]
                                 -> on_voice(imbe_frames, spk, t)  [the heard voice]

Because a P25 channel is half-duplex (one radio keys at a time), a key-up is
EITHER a data burst OR voice, never both -- so a clip is simply GPS-or-voice.
Voice is decoded WHOLE with the tiling decoder (tracks clock drift across a long
key-up with no seam drops), so audio replays a beat after de-key but complete.

The two layers are fused by the unit ID: the voice Link Control source is the
same ID the GPS plots, so the talking unit lights up on the map where it is.

Sealed engines bolted in, clean plumbing:
  - GPS decode  = live_core.decode_at (the proven robust acquisition), unchanged.
  - Voice + speaker = voice_frames.decode_voice_segment_tiled (whole-key-up).
Nothing here knows about sound cards, audio output, or the GUI -- the same
engine runs live and in a replay self-test, validated before any hardware.
"""
import time, os, sys, threading, queue
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontend import c4fm_rx_taps
from live_core import decode_at, detect_in_segment, split_nmea
from voice_frames import decode_voice_segment_tiled

# gate tuning (aligned with live_core; a transmission is captured onset->de-key)
WIN = 1024
HOP = 512
RATIO_K = 8.0
RATIO_ABS_MIN = 8.0
RELEASE_FRAC = 0.25        # de-keyed when ratio falls below this * trigger ...
DEKEY_HOPS = 10            # ... for this many consecutive hops (~0.1 s)
PREROLL_S = 0.35
MAXTX_S = 40.0            # safety cap on one captured transmission
MINTX_S = 0.3
NOISE_EWMA = 0.02


class ComboDecoder:
    def __init__(self, fr0, on_report=None, on_speaker=None, on_voice=None, on_status=None):
        self.fr0 = int(fr0)
        self.on_report = on_report or (lambda *a: None)
        self.on_speaker = on_speaker or (lambda *a: None)
        self.on_voice = on_voice or (lambda *a: None)
        self.on_status = on_status or (lambda *a: None)
        self.taps = c4fm_rx_taps(self.fr0)
        self.wnd = np.hanning(WIN)
        self.f = np.fft.rfftfreq(WIN, 1.0 / self.fr0)
        self.lo = (self.f >= 100) & (self.f <= 2900)
        self.hi = (self.f > 3000) & (self.f <= 10000)
        self.buf = np.zeros(0, dtype=np.float64)
        self.buf0_abs = 0
        self.filled = 0
        self.hoppos = 0
        self.noise = 1.0
        self.state = 'IDLE'
        self.trig = RATIO_ABS_MIN
        self.onset_abs = 0
        self.dekey = 0
        self.last_spk = None
        self.reports = 0
        self.tx = 0
        # Room 2: a decode thread drains stored clips so Room 1 (the gate, run by
        # feed()) never blocks on the heavy whole-key-up decode. feed() just
        # enqueues the clip the instant the radio un-keys and returns.
        self.segq = queue.Queue()
        self._dead = threading.Event()
        self._decoder = threading.Thread(target=self._decode_loop, daemon=True)
        self._decoder.start()

    def _ratio(self, win):
        P = np.abs(np.fft.rfft(win * self.wnd)) ** 2
        return P[self.lo].sum() / (P[self.hi].sum() + 1e-12)

    def feed(self, block):
        block = np.asarray(block, dtype=np.float64).ravel()
        self.buf = np.concatenate([self.buf, block]); self.filled += len(block)
        while self.hoppos + WIN <= self.filled:
            a = self.hoppos - self.buf0_abs
            self._gate(self._ratio(self.buf[a:a + WIN]), self.hoppos + WIN)
            self.hoppos += HOP
        # keep the buffer from the current onset (or recent tail) forward
        if self.state == 'KEYED':
            keep_from = self.onset_abs - int(PREROLL_S * self.fr0)
        else:
            keep_from = self.filled - int((PREROLL_S + 1.0) * self.fr0) - WIN
        if keep_from > self.buf0_abs:
            cut = keep_from - self.buf0_abs
            self.buf = self.buf[cut:]; self.buf0_abs += cut

    def _seg(self, start_abs, end_abs):
        a = max(0, start_abs - self.buf0_abs)
        b = end_abs - self.buf0_abs
        return self.buf[a:b].copy()

    def _gate(self, r, pos_abs):
        if self.state == 'IDLE':
            self.trig = max(RATIO_ABS_MIN, RATIO_K * self.noise)
            if r > self.trig:
                self.state = 'KEYED'; self.onset_abs = pos_abs - WIN; self.dekey = 0
                self.tx += 1
            else:
                self.noise = (1 - NOISE_EWMA) * self.noise + NOISE_EWMA * min(r, 5.0)
            return
        # KEYED: hold the whole key-up; on de-key, hand the stored clip to Room 2.
        keyed_len = pos_abs - self.onset_abs
        rel = RELEASE_FRAC * self.trig
        self.dekey = self.dekey + 1 if r < rel else 0
        ending = self.dekey >= DEKEY_HOPS or keyed_len >= int(MAXTX_S * self.fr0)
        if ending:
            seg = self._seg(self.onset_abs - int(PREROLL_S * self.fr0), pos_abs)
            self.state = 'IDLE'; self.noise = max(self.noise, 1.0)
            if len(seg) >= int(MINTX_S * self.fr0):
                self.segq.put((self.tx, seg))      # hand off -- Room 1 is free again

    def _decode_loop(self):
        """Room 2: drain stored clips and route each. Isolated -- a decode error
        on a malformed clip is logged and skipped, never raised, so one bad clip
        can't take the decoder down."""
        while not self._dead.is_set():
            item = self.segq.get()
            if item is None:
                self.segq.task_done(); break
            txn, seg = item
            try:
                self._process_segment(txn, seg)
            except Exception as e:
                self.on_status('tx %d: decode error (%s) - skipped' % (txn, e))
            self.segq.task_done()

    def _process_segment(self, txn, seg):
        """One whole stored key-up -> GPS (a data burst) or voice (whole-key-up
        tiling decode). Half-duplex: a key-up is EITHER a data burst OR voice."""
        t = time.time()
        onsets = detect_in_segment(seg, self.fr0) or [PREROLL_S]
        for ts in onsets[:3]:
            pay = decode_at(seg, self.fr0, ts, self.taps)
            if pay:
                gga, pp = split_nmea(pay)
                if gga:
                    self.reports += 1
                    self.on_report(gga, pp, t)
                    return
        # not a GPS burst -> voice; decode the WHOLE key-up (no seam drops)
        spk, tgid, nac, voice, n = decode_voice_segment_tiled(seg, self.fr0)
        if n == 0:
            self.on_status('tx %d: no lock (weak)' % txn)
            return
        if spk is not None:
            self.last_spk = spk
            self.on_speaker(spk, tgid, nac, t)
        self.on_voice(voice, spk, t)
        self.on_status('tx %d: voice %d LDU, speaker %s tg %s nac %s'
                       % (txn, n, spk, tgid,
                          ('%03X' % nac) if nac is not None else '?'))

    def flush(self):
        """Replay/self-test: push any in-progress key-up, then wait for Room 2 to
        finish everything (live mode never calls this -- the decoder runs on)."""
        if self.state == 'KEYED':
            seg = self._seg(self.onset_abs - int(PREROLL_S * self.fr0), self.filled)
            self.state = 'IDLE'
            if len(seg) >= int(MINTX_S * self.fr0):
                self.segq.put((self.tx, seg))
        self.segq.join()


# --- replay self-test: prove GPS + CURRENT SPEAKER routing on a recording ----
def _replay(wavpath):
    import wave
    w = wave.open(wavpath, 'rb'); fr0 = w.getframerate(); nch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768.0
    w.close()
    if nch > 1: x = x[::nch]
    def rep(gga, pp, t): print("  GPS      %s   %s" % (gga, pp or ""))
    def spk(uid, tgid, nac, t):
        print("  SPEAKER  unit %d talking (tg %s, nac %s)"
              % (uid, tgid, ('%03X' % nac) if nac is not None else '?'))
    def voi(frames, s, t): print("           (voice: %d IMBE frames, %.1fs audio)"
                                 % (len(frames), len(frames) * 0.02))
    def sta(m): pass
    dec = ComboDecoder(fr0, on_report=rep, on_speaker=spk, on_voice=voi, on_status=sta)
    print("COMBO replay: %s  (%d Hz, %.1fs)" % (os.path.basename(wavpath), fr0, len(x) / fr0))
    BLK = 2048
    for s in range(0, len(x), BLK):
        dec.feed(x[s:s + BLK])
    dec.flush()
    print("  -> %d transmissions, %d GPS reports\n" % (dec.tx, dec.reports))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        _replay(p)
