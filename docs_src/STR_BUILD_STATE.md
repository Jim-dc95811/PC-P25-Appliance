# System Technical Reference — BUILD STATE (resume anchor)

**What this is:** I (Claude) am building the **System Technical Reference** — the full
self-contained reproduction blueprint for the PC P25 Appliance, Jim's request 2026-12-06.
Scope (Jim chose): **whole system self-contained**, **full DSP derivation**, **voice =
integration + rebuild appendix**. Output = house-styled PDF rendered from
`docs_src/system_technical_reference.html`, delivered to Jim's Downloads, committed, ledgered.

**If you are a resuming Claude:** the HTML file on disk is the bank. Continue appending the
remaining parts at the `<!--NEXT-->` sentinel (Edit: old_string `<!--NEXT-->`, new_string =
`<chunk>\n<!--NEXT-->`). Render with `docs_src/render_str.py` (Playwright Chromium page.pdf).
House style = navy #16365c / gold #c6952a, Letter, break BETWEEN subjects (p/li/td
break-inside:avoid; h2/h3 break-after:avoid; NEVER section{break-inside:avoid} — it strands pages).

## Outline + status  (✔ = written to the HTML on disk)
- [x] Cover + how-to-read + TOC
- [x] Part A — The whole machine (signal path SVG, invariants, port map, process model)
- [x] Part B — Physics & radio front end (C4FM, Tier-1, detector tap, UFO202, hardware BOM)
- [x] Part C — Audio capture & fan-out (splitter: WASAPI excl, :7355, self-heal)
- [x] Part D — The decode engine (FULL derivation: frontend/fsk4_demod/framer/bch_nid/pdu_blocks + gate) [D1-D8]
- [x] Part E — Your own position (Garmin D800, serial NMEA, self-fold, :10110, PLKT)
- [x] Part F — The map server (units_kml: StreamParser, .tpkx bundle format, tiles, alarms, endpoints)
- [x] Part G — Voice (dsd-fme integration + REBUILD APPENDIX: LDU/Annex-H/LC-source-ID/mbelib)
- [x] Part H — Dispatch & offline directions (QR air-gap, OpenCV reader, Valhalla route_engine, qr_svg)
- [x] Part I — The appliance (boot orchestrator, P25Display/WebView2, install/autostart, OS harden, Win10 deploy, network)
- [x] Part J — The laws (version/sanctified-folder discipline, receive-only/offline/QR-only)
- [x] Part K — The code, coder to coder (jam session: K1 house style, K2 kernel, K3 plumbing, K4 specialist+libs, K5 the .bat nightmare)  [Jim adds, 2026-12-06]
- [x] Appendix A — Dependency manifest
- [x] Appendix B — Constants reference (every magic number)
- [x] Appendix C — NMEA / $PLKT wire protocol
- [x] Appendix D — Landmines compendium
- [x] RENDER → 42-page PDF, delivered to Jim's Downloads 2026-12-06. SOURCE committed docs_src/system_technical_reference.html + render_str.py.
- [ ] Document-List ledger row (repo docs/DOCUMENT_LIST.md + master C:\Current Master Folder\Document List.txt) — pending

## Key derived facts already captured from the live v4.0 source (so they're banked even pre-draft)
- Ports: splitter PCM 127.0.0.1:**7355** (s16le mono 48k); map **8080**; NMEA feed **10110**; single-instance lock 8099.
- Front end (frontend.py): DC-remove → rmsagc one-pole (alpha .01, out=v·k/√rms) → convolve c4fm_rx_taps.
  c4fm_rx_taps = irfft of RX de-emphasis D(f)=sinc(πf/rate) [sin t / t], fftshift, centered on argmax,
  ntaps=(sps*span)|1, span 9, normalized to unit sum. Then normalize to std √5 before the demod.
- Demod (fsk4_demod.py): OP25 MMSE tracking_loop_mmse. TAPS=fsk4_taps.npy (129×8 interpolator). 
  K_SYMBOL_SPREAD .01, K_SYMBOL_TIMING .025, K_FINE .125, K_COARSE .00125, spread nom 2.0 clamp [1.6,2.4].
  symbol clock +=symrate/fs; on >1, fractional interp (imu of 128 steps), out=2·interp/spread; 4-region
  spread AGC around ±spread/±1.5spread; timing from interp vs interp_p1; fine/coarse freq integrators.
- Slicer: LVL2DIBIT=[3,2,0,1]; levels -3,-1,+1,+3 via np.digitize(sym,[-2,0,2]); try polarity ±1.
- Framer (framer.py): MAGIC=0x5575F5FF77FF (48 bits=24 dibits). sync = sliding 48-bit acc, popcount(acc^MAGIC)≤6.
  NID = fb bits[48:114] skipping 70,71 (status) → bch_nid.nid_codeword → (nac 12b, duid 4b, ec). 
  valid: ec 0-4; duid∈{0,3,7,12,15}&!parity OR duid∈{5,10}&parity. MAXLEN per duid (data duid 0xC=31000).
- NID FEC (bch_nid.py): BCH(63,16) over GF(2^6) (GFexp/GFlog), Berlekamp-Massey + Chien; nid_codeword(acc64).
- PDU (pdu_blocks.py): strip every 36th dibit; 1/2-rate blocks at bit 112+k*196; viterbi_deinterleave_12
  (49-step, 4-state, _NEXT trellis, _DEINT 196-bit interleave) → 12 bytes. Also block_deinterleave_34 (rate-3/4,
  8-state _STMAP/_PAIRS →18 bytes), crc16 poly x^12+x^5+1, crc32 poly 0x04C11DB7.
- Payload = ASCII; split_nmea regex $..GGA + $PP25,[0-9]+; trust gate _good = "GGA" in p AND "$PP25,907" in p.
- Gate (combo_core/live_core): band-ratio lo 100–2900 Hz / hi 3000–10000 Hz; trig=max(8, 8·noise_median);
  idle ratio ~1–2, burst ~1600–3500; capture whole key-up (PREROLL .35s, MAXTX 40s, dekey 10 hops<.25·trig);
  Room 1 gate (feed) hands clip to Room 2 thread (bounded q, drop-oldest). WIN 1024 HOP 512.
- GPS self (traveler_pc): SELF_ID "LOOKOUT"; Garmin binary first then serial; fix≥1 trusted (reject only 0);
  NmeaServer :10110 broadcasts $..GGA+$PP25,LOOKOUT + $PLKT,LINK/AUDIO/GPS,UP|DOWN heartbeats (5s).
- Garmin (garmin_usb.py): USB id 091E:0003; interface GUID {2C9C45C2-8E7D-4C08-A12D-816BBAE722C0}; SetupAPI+
  CreateFileW; IOCTL INTERRUPT_IN 0x222140, BULK_OUT_PKT_SIZE 0x222144; packet <B3xH2xI (type,id,len)+data;
  Start_Session(transport id5)→Session_Started(id6)+unit id; Start_Pvt(appl id10 data=<H>49)→PVT(id51) ~1/s on
  INTERRUPT pipe as 64B chunks until <64 (reassemble!); D800 <ffffhdddffffhi: alt,epe,eph,epv,fix(i16),tow,
  lat,lon (RADIANS→×180/π), east,north,up,msl,leap,wn; MSL alt=alt−msl; fix 0/1 nofix 2=2D 3=3D 4/5 diff.
- Map server (units_kml.py v1.16): StreamParser pairs GGA + next $PP25; _SENTENCE regex, XOR checksum; RMC→date;
  PLKT LINK/AUDIO/GPS/SPEAKER/NAC. /units.json (browser), build_kml+/open.kml (ArcGIS NetworkLink refresh 3s).
  .tpkx = Esri Compact Cache V2 by direct byte-seek: bundle name tile/L%02d/R%04xC%04x.bundle (128×128 tiles);
  index at base+64+((y-rb)*128+(x-cb))*8 → 8-byte LE: off = v&((1<<40)-1), sz = v>>40; base = header_offset+30+n+m.
  .mbtiles sqlite, TMS row flip (1<<z)-1-y. No default map; scan /tmp/mountd or LOOKOUT_MAP_ROOTS or maps_folder.txt.
  Endpoints: GET /units.json /maps.json /m/<slug>/{meta.json,tiles/z/x/y} /destination.json /route.json /camera.json
  /qr.svg /phone /open.kml /fetchlog; POST /destination /expire /drop /camera /admin/aliases; /pick-map localhost-only.
  STALE_S 90; EXPIRE_S 7200 (0=never, live via /expire, settings.json); SPEAKER_HOLD_S 8; ALARM_AFTER_S 15.
  Route: _current_route serialized under _route_compute_lock (Valhalla Actor not thread-safe), cached by rounded ends.
- Directions (route_engine.py): Valhalla Actor loaded once; tile_dir re-pointed beside valhalla.json (finds
  C:\valhalla_data first); drop stale tile_extract; decode_polyline precision 6 (÷1e6, NOT Google 1e5);
  costing auto, units miles; returns {coords, steps, miles, minutes}; graceful off if no pyvalhalla/tiles.
- QR encoder (qr_svg.py): pure-Python byte-mode QR v1-4, EC M→L, single data block; GF(256) poly 0x11d RS;
  MAX_BYTES 78; finder/align/timing/format, 8-mask penalty pick; qr_svg() SVG; lan_ip() via UDP connect 8.8.8.8:80.
- Voice (voice_frames.py + imbe_ota.c): FIXED-timing demod (no MMSE — NID/LC region right after sync wobbles
  under MMSE when fs=10×symrate). _Reader status symbol every 36 dibits (status_count starts 21 at LDU body =
  57 dibits in). Annex-H deinterleave iW/iX/iY/iZ (TIA-102.BABA) → imbe_fr[8][23]. extract_voice: 9 IMBE frames/LDU,
  gaps _VOICE_GAPS=[0,0,20,20,20,20,20,20,16]. LDU1 Link Control (DUID 5): 3 gaps of 20 dibits before IMBE 3/4/5
  carry 12 DATA hex words 11..0; group-voice LCO 0 → talkgroup=lcinfo bits16-32, SOURCE unit=bits32-56 (the
  CURRENT SPEAKER join key). duid 5=LDU1, 10=LDU2. Per-keyup MAJORITY vote of source/tgid/nac. tiled decode
  (trusted-middle, trust 2.5s lead 0.7s) for long key-ups (clock drift). imbe_ota.c: mbelib
  mbe_processImbe7200x4400Frame (144-bit OTA Frame/ECC path, NOT 88-bit Data path), 160 samples/frame @8kHz;
  QUALITY total bad (bad = errstr has 'R'); Rule#1 mute key-up if bad_frac > VOICE_MAX_BAD_FRAC .55. IMBE 4.4k,
  patents expired → mbelib legal. P25 Phase-1 conventional; AMBE+2 only for Phase-2 (not needed).
- Splitter (splitter.py): WASAPI exclusive (blocksize=0, int16, ch1 then ch2; shared fallback blocksize 2048);
  binds :7355 BEFORE opening card; _resolve_by_name after bus rescan (dodge PortAudio stale-index -9996);
  STALL_S 12 silence watchdog → sd._terminate()+_initialize() rescan + reopen; DEV_HINTS name match; backoff 3→30s.
- Boot (appliance_display.pyw): logon task runs pythonw appliance_display.pyw "<System Files>" (NOT the Start bat).
  Order: splitter (own min console, Start Splitter.bat) → 2s → map server units_kml + decoder traveler_pc
  --serve --self-gps (windowless, no --device) → dsd-fme (waits for :7355 feed_up, own min console) → QR reader.
  Then wait :8080 → P25Display.exe (WebView2, NO browser fallback). Watchdog 5s respawn map/dec/qr; splitter on
  feed down >25s; display only on crash (clean exit 0 = stand down; crash-cap 3-in-60s). Heartbeat 30s. Single-inst :8099.
- dsd-fme launch: `dsd-fme -f1 -i tcp -N` reads 127.0.0.1:7355 as libsndfile RAW/PCM_16/LE/mono/48k (matches). Minimized.
- Display host P25Display.exe: our lean WebView2 host, built on Jim's PC from C:\Shared\P25 Display Build\Program.cs
  (proxy blocks .NET SDK here). No Edge, no fallback (fail loud). MIN button posts "minimize" (host already handles).
  WinForms: no control-level AcceleratorKeyPressed (WPF only) → inject JS via AddScriptToExecuteOnDocumentCreatedAsync.
- OS harden (harden_power.ps1, re-run every logon task): never sleep/blank, USB selective suspend OFF (AC+batt),
  hibernate off, power/sleep buttons = Do nothing, Fast Startup off, chkntfs /d. Cause of overnight-silent-decode =
  a Windows/vendor update re-enabling USB selective suspend. powercfg GUIDs: buttons 4f971e89, powerbtn 7648efa3,
  sleepbtn 96996bc0, usb-suspend subgroup 2a737441 setting 48e6b7a6.
- Network (official .137 static scheme): box STATIC 192.168.137.1 / mask 255.255.255.0 / dead-end gw+DNS 192.168.137.233
  (nothing answers there) + box Wi-Fi OFF = host-enforced airgap, no router firewall rule needed. Router (GL
  MT3000/MT6000) set to LAN 192.168.137.2, DHCP 192.168.137.3-.7 (reach it once at factory 192.168.8.1, then change).
  map/QR http://192.168.137.1:8080/; WAN=optional Starlink (box stays offline). Phone QR dynamic via qr_svg.lan_ip().
- Win10 deploy: OOBE offline → local admin; online-once: Python3 (+PATH), Start bat (numpy scipy pyserial sounddevice
  opencv-python pillow pyvalhalla==3.9.3), WebView2 Runtime, Garmin USBDrivers_2312.exe (needs .NET 3.5, Windows fetches);
  Install autostart → reboot → prove → auto-login → box static 192.168.137.1 + dead gw .233 + Wi-Fi off, router LAN .137.2
  / DHCP .3-.7 → freeze (disable WU); the dead-gateway airgap is the enforcement, no router firewall rule needed.
  Reset-fails ladder: reagentc/DISM RestoreHealth/sfc → USB clean install (Rufus, match msinfo32 BIOS mode → GPT/UEFI).
- DISPATCH QR Broadcaster v5 (Jim attached the HTML 2026-12-06; dispatch side, Part H1): a single
  OFFLINE HTML page on the dispatcher's PC. Dispatcher pastes a Google-Maps coordinate (Ctrl+V anywhere,
  or the Paste button via navigator.clipboard) + optional 30-char address/name; a QR renders LIVE (flash
  animation on change); the tab is screen-shared into a Teams meeting the crew is in. Coordinate parse =
  3 regex: labeled lat/lon; decimal pair (≥3 decimals, sep ,;|/); space-separated (≥4 decimals); validated
  -90..90 / -180..180. PAYLOAD (the QR content): if a name is given → JSON {"name":name,"message":"lat, lon"}
  (name trimmed so total ≤78 bytes); else the BARE coordinate string "lat(.6f), lon(.6f)". ASCII only, MAX_BYTES 78.
  QR encoder = the SAME qr_svg.py byte-mode v1-4 EC M→L single-block, ported to JS verbatim. The box GMDS QR
  reader accepts the same coordinate forms + the JSON {name,message}. Nothing here touches the box (optical air gap).
- Deps: Python 3; pip numpy scipy sounddevice pyserial opencv-python pillow pyvalhalla(3.9.3); WebView2 Runtime;
  dsd-fme-portable (bundled); Garmin USB driver; Valhalla tiles (C:\valhalla_data, built by Routing Tiles Builder).
</content>

## AUDIT FIX PASS (2026-12-06) — IN PROGRESS · compaction-safe resume notes

Fresh-eyes audit found plumbing/appliance/map SOLID but the decode-KERNEL promise
("rebuild from this page alone") not met. Jim: "fix everything to your discretion, you are lead."
Also done+committed: CLAUDE.md "sabotage"->"regression"; CLAUDE.md reference-first mandate.

GOAL: edit docs_src/system_technical_reference.html -> re-render `python3 docs_src/render_str.py`
-> deliver to Jim's Downloads as System_Technical_Reference.pdf (Drive label stays "Wizard Eyes Only")
-> bump ledger Last-updated: master C:\Current Master Folder\Document List.txt (verify-it-landed!)
   + repo docs/DOCUMENT_LIST.md.

SOURCE for all tables: /home/claude/pc-p25-appliance/receiver/System Files/
  pdu_blocks.py  bch_nid.py  voice_frames.py  framer.py  fsk4_taps.npy  fsk4_demod.py

DONE (in HTML, committed WIP): B1 P25 def; D4 taps->AppxB + gen_interpolator_taps; K2 taps->AppxB;
  H1 dispatcher double-clicks Dispatch_QR_Broadcaster.html; B3 "how do you know level is right" 55-65% self-check.

REMAINING edits:
1. A2 Invariant 1 (lines ~316-321) FAILED to apply (apostrophe char mismatch) — REDO: re-read exact bytes.
   Make it: LC source ID = unit IDENTITY, matched to a position it already reported (NOT a fix pulled from voice).
2. D6 (~759-772, figcaption 755-756):
   - NID "bits 48…114 skipping 70,71" -> say HALF-OPEN raw-frame slice fb[48:114] (66 pos) minus status fb[70],fb[71] = 64 bits.
   - Reconcile w/ D7: these are RAW-frame coords (status present). After strip, NID = contiguous bv[48:112], data at bv[112]+k*196. NO overlap; different frames.
   - parity = LSB (64th bit) of NID codeword, an even-parity bit; _valid() uses it as OP25 DUID gate.
   - BCH: GF(2^6) primitive poly x^6+x+1 (0x43), a^6=a+1; GFexp/GFlog (64 each) in AppxB.
   - figcaption: status every 36th dibit FROM FRAME START; first at dibit 35 (inside NID region -> why NID skips 2 bits).
3. D7 (~783-793): status phase first dibit index 35, every 36th: (d+1)%36==0 -> 35,71,107...;
   "bit offset 112" is in the STATUS-STRIPPED bv (sync48+NID64=112); _DEINT "given in full in AppxB".
4. G3 (~1135-1147): iW/iX/iY/iZ "reproduced in AppxB"; mbelib ships in the package (AppxA), island carries it.
5. AppxB: insert NEW subsection before line ~1702 "<h2><span class=\"n\">C</span>": "Big tables — full reproduction constants" <pre> blocks:
   - fsk4_taps 129x8 regen: cd "receiver/System Files"; python3 -c "import numpy as np;t=np.load('fsk4_taps.npy');print('\n'.join('  '.join('%+.6f'%v for v in r) for r in t))"
     (was /mnt/user-data/outputs/strfix/taps_dump.txt — EPHEMERAL, regen).
   - _DEINT (196): pdu_blocks.py L16-29.  _NEXT L30, _PAIRS L59-60, _STMAP L61-63.
   - GFexp[64],GFlog[64]: bch_nid.py L5-6.  iW,iX,iY,iZ: voice_frames.py L37-48.
6. Glossary: new "§0.2 Acronyms & terms" after §0.1 Contents </ol> (~L194) before </section>: table of
   P25,C4FM,dibit,NID,NAC,DUID,BCH,Viterbi,FEC,PDU,NMEA,MMSE,AGC,PVT,IMBE,LDU,LCO,WASAPI,.tpkx,OP25,DSD,GMDS,RNDIS,OOBE,$PP25,$PLKT,LOOKOUT,Tier-1.
7. Nits: A1 stray `opacity:.0` (grep it); "combo platter" define inline (~L1078); ":10110 on 0.0.0.0" one-clause why in AppxB NMEA-feed row.
