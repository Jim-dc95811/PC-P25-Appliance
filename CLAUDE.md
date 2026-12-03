# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** This file is the durable orientation: the resume
protocol, the architecture rule, the current state, and the landmines. The dated
build history is in **`JOURNAL.md`** (reference, not required reading). **Public
repo — keep this file public-safe** (no employer/agency names; Jim's own name is
fine).

---

## 🧭 READ ME FIRST — PICTURE THE SYSTEM  ·  ⛔ PERMANENT, DO NOT DELETE OR REWRITE

*(This block is the fixed orientation for every Claude. Leave it in place and leave it worded as-is. Change it ONLY when the real architecture changes — and then change the **drawing and these cliff-notes together, as one**. It is deliberately version-agnostic: no version numbers, no build status, nothing that goes stale. Do not "tidy" it, move it, or fold it into another section.)*

**The very first thing you do — before the sanctified-folder rule below, before the resume protocol, before touching anything — is open the master system diagram:**

### 👉 `docs/images/master_system_diagram.png`  (source: `docs_src/master_system_diagram.html`)

It is the whole machine on one page. Thirty seconds there gives you the correct mental model that a summary or a compaction will NOT. The cliff-notes below are that same drawing in text, so you are oriented even before you open the image. **The drawing and these cliff-notes are one artifact — if you change either, change both (and re-render with `docs_src/render_master.py`).**

```text
DISPATCH (online, a SEPARATE PC) ─ not the box, never networked to it
   Google Maps → copy lat,lon → QR Broadcaster (1 web page → 1 QR) → Teams → crew phone shows the QR
                                                                                 │
                                              optical air gap  (the QR crosses as LIGHT only)
                                                                                 ▼
THE BOX — one Windows PC, FULLY OFFLINE ──────────────────────────────────────────────────────────
   Radio (P25 fleet, off the air)
      → Audio interface (USB sound card: detector audio = voice + GPS, ONE feed)
         → SPLITTER — owns the card (WASAPI exclusive); fans raw PCM on :7355 to every reader
              ├─→ dsd-fme  (reads :7355) → VOICE, played out loud ON the box
              │        └─ Loopback capture → Voice server :8081 → out to the devices   (v3.27, BUILDING)
              └─→ DECODER  (reads :7355) → fleet POSITIONS                 ("the brain")
   GPS puck             → MY POSITION (your own fix, NMEA)                 ┐
   Camera ←(QR)→ DIRECTIONS CAPTURE (:8090) → destination PIN             ├─→ MAP SERVER (:8080)
   Offline maps (.tpkx)                      → map tiles                  ┘        │
                                                                                   │
        Ethernet → [cable] → Router (AP mode, DHCP off) → over Wi-Fi → Phone · Tablet · Laptop
                                            (each: live map + pin + voice*)   *voice to devices = v3.27, BUILDING
           └─ optional Starlink on the Router's WAN → internet for the units + screen-share the map on Teams (box stays offline)
───────────────────────────────────────────────────────────────────────────────────────────────────
PORTS    :7355 splitter PCM (dsd-fme + decoder read it) · :8080 map · :10110 NMEA/GPS feed · :8090 directions · :8081 voice (v3.27)
OFFLINE  the only thing that ever enters is a QR, as light. No internet, no cell, no cloud.
NETWORK  the BOX is DHCP + gateway at 192.168.137.1; the Router is a DUMB AP (its DHCP off). One subnet, one QR.
VOICE    plays on the box via dsd-fme, NOT in the receiver (since v3.24; don't "restore" it there). v3.27 (BUILDING) also
         streams it to the devices via a WASAPI Loopback capture → Voice server :8081 — a serial TAP of the box audio, NOT a splitter.
P25      one half-duplex channel: ONE radio keys at a time. GPS rides the quiet between calls; the speaker's
         own fix comes from the voice frame's Link Control source ID. There is no simultaneous voice+GPS.
```

**One-line reading:** the radio audio is split once on `:7355` — **dsd-fme** speaks the fleet aloud on the box, the **decoder** turns it into map positions; your **GPS** and a QR'd **destination** join them on the **map server** (`:8080`), served out the **Ethernet** to a **dumb AP** and over **Wi-Fi** to every screen — all while the box stays offline.

---

## 📁 FIRST, ALWAYS — the sanctified master folder + the version rule

**This is the primary rule of the project. It outranks everything below it.**

- **The sanctified folder is `C:\Current Master Folder`** on Jim's PC (reached via the bridge). The live, authoritative copy of the project lives there. **GitHub is RAM** — scratch space for testing only. The folder wins over GitHub, always.
- **The single ruling file is `C:\Current Master Folder\Version Revision Notes.txt`.** Read it first. It carries the standing rule and the full version history for the whole project.
- **The current version lives ONLY in the master-folder root; Archive holds ONLY superseded versions; the same version name is NEVER in both at once.** (Current = the newest `vX.Y` in the root; every superseded version is moved to Archive.)
- **The standing rule, no exceptions:** nothing on any file changes in any way without —
  1. **FREEZE** — copy the current (soon-to-be-old) version folder intact into `C:\Current Master Folder\Archive\` (one frozen copy per version, never overwritten).
  2. **BUMP** — rename the root folder to the new version **and** update every in-app version string together (`traveler_pc.py` `VERSION`, `traveler_launch.pyw` window title, `map.html` `<title>` and the on-screen bar). After this the old version is only in Archive and the new one only in the root.
  3. **NOTE** — add a dated entry to Version Revision Notes saying exactly what changed.
  4. **EDIT** — only now make the change.
- **Division of labor** (Claude works over the bridge — it can *write* files and whole folders to the PC and into Archive, but **cannot move, rename, or delete** there): **Claude** builds the new `vX.Y` folder in the root (old files + the changed file + all version strings bumped) and updates Version Revision Notes — the change lands *only* in the new folder, never edited in place; **Jim** moves the old version folder into `Archive\` when done (an intact Explorer move, no duplicate, no collision).
- **Every version folder carries an `Appliance Autostart` subfolder** (`Install autostart.bat` + `install_autostart.ps1` + `stand_up_ap.ps1` + `appliance_display.pyw`) so the box can be re-pointed to that version without hunting for the installer. Carry it into every new `vX.Y`.
- The visible/running version is the tell for which build is live; it must **always equal the folder name**. This rule exists because the box kept saying one version on the outside and another the moment it ran.

Current live version: **v3.26** — `C:\Current Master Folder\Claude McNally P25 Receiver v3.26` (self-healing splitter **+ a Config A wired-AP test, run-once**; both **built, NOT yet proven on the tablet**). **v3.25 is the last PROVEN build** (Jim's fallback if v3.26 doesn't pan out). Jim moves v3.25 to Archive. **v3.27 is fully SPECCED but NOT built — voice to the remote devices; see "Next build — v3.27" below. Prove v3.26 first, then cut v3.27.**

### How to cut a new version — the exact mechanical steps (what actually works over the bridge)

The package is ~106 MB (dsd-fme + binaries), too big to push whole over the bridge. So the **clone trick**: **Jim clones the folder, Claude swaps only the changed files.** For a change from version X.Y → X.Z:

1. **(Jim) CLONE / FREEZE.** In `C:\Current Master Folder`, copy the current `...vX.Y` folder and rename the copy `Claude McNally P25 Receiver vX.Z`. The heavy unchanged binaries ride along for free; the old folder is still there to move to Archive in step 4.
2. **(Claude) SWAP + BUMP.** Build the changed file(s) from the **exact current bytes** (read them off disk or the shipped zip — never a stale workspace copy), and `device_commit_files` them into the new `...vX.Z` folder — **including the 3 product version strings bumped together**: `System Files\traveler_pc.py` `VERSION = "X.Z"`, `System Files\map.html` `<title>` **and** the on-screen `#bar`, `System Files\traveler_launch.pyw` `root.title(...)`. Then **re-list the folder to confirm each landed** (size/mtime changed) — "written, no rejections" alone is NOT proof, and the bridge re-sends a reused `stagedPath`, so commit each from a **fresh** `/mnt/user-data/outputs/<unique>/` path.
3. **(Claude) NOTE.** Stage `Version Revision Notes.txt`, add a dated `vX.Z` entry at the **top** of the history, set `CURRENT VERSION: X.Z`, demote the old entry from `-- current`, and commit it back (pass `expectedMtimeMs` from the stage as a guard).
4. **(Jim) ARCHIVE + SHARE.** Move the old `...vX.Y` folder into `Archive\`, and copy the new folder to `C:\Shared` for the tablet.
5. **(Jim) PROVE.** Install autostart → reboot (or run the Start `.bat`) and do the **functional** test for this specific change — not a process-liveness check. The map must draw, the fix must work, the thing you changed must be *seen* to work.
6. **(Claude) ONLY AFTER PROOF.** Flip this file's current-state wording from "built, unproven" to "proven", and only then advance any **public download pointer** (README / site / Google Drive).

**GitHub vs. public announce:** pushing source to the repo is fine any time (GitHub is RAM/dev — keep `receiver/` + `appliance/` mirroring the master folder). What waits for a passed tablet test is the **public announce**: the README/site/Google-Drive download link that sends crews at a version. Never advance those to an unproven version.

---

## ⛔ RESUMING? READ THIS BEFORE YOU TOUCH ANYTHING.

If you are picking this up from a summary or a compaction, **you do not understand
this system yet** — no matter how oriented the summary made you feel. A summary is
**NOT a source of truth**: it over-weights whatever the last session was doing and
reads like marching orders. Jim's #1 pain is a resuming Claude who comes in bold
and breaks things it never took the time to learn. **Slow is correct.**

**⚠ THE TRAP EVERY RESUMING CLAUDE FALLS INTO (Jim, 2026-11-29) — read this before you reason about voice or GPS at all.** A P25 channel is **one half-duplex RF frequency: only one radio keys it at a time.** Two units never transmit together — a second would just collide. So there is **NO "decode GPS *during* voice"** case except the **speaker's own** location. Voice and the periodic `$PP25` GPS bursts are serialized on the air by physics: GPS rides the **quiet channel between calls**; during a key-up the only position that can exist is the talking unit's, and we get it from the voice frames' **Link Control source ID**, not by listening for a second transmitter (there isn't one). That is why the decoder is **voice-priority** by design: once a key-up reads as voice it stops trying for GPS until de-key. If a summary left you assuming simultaneous voice+GPS, or two units at once, that is the exact wrong assumption — drop it now, before you touch anything. (This keeps recurring after every compaction; do not be the next one.)

**Before you edit ANY file, do these four things, in order:**

1. **This is ONE standalone project — NO shared engine, NO sealed code, NO other repo (Jim, 2026-11-29).** Every file here is this project's own; edit any of it directly. (A stale `.githooks` pre-commit guard may still block a `receiver/` commit — it's obsolete; commit with `ALLOW_RECEIVER_SYNC=1` or delete `.githooks`.)
2. **The folders are organization, not a privilege boundary:** `receiver/` = the decode + map code (traveler_pc, combo_core, imbe_decode, units_kml, map.html, GPS readers…); `appliance/` + OS config = the boot / hotspot / hardening layer. Change whichever the task needs — nothing is off-limits.
3. **Read the file(s) for the subsystem you're touching, in full** (map below).
4. **Reply to Jim first** with: (a) which layer, (b) what reads/writes that file,
   (c) the one thing that breaks if you're wrong. **Then wait for his go.** Do not
   edit, then explain. Understand, confirm, then edit — one step at a time.

### Subsystem → read these first
| Touching… | Read first (in full) |
|---|---|
| Wi-Fi hotspot / SSID / key | `appliance/wifi/stand_up_ap.ps1` + the loopback & ICS landmines |
| Boot / provision / autostart | `appliance/boot/provision.ps1` + `install_autostart.ps1` |
| The display host | `appliance/display/Program.cs` + `appliance/kiosk/appliance_display.pyw` |
| Power / sleep / USB hardening | `appliance/hardening/Harden the power settings.bat` + the power landmines |
| GPS / MY POSITION | `receiver/System Files/nmea_gps.py` + `garmin_usb.py` + the u-blox landmine |
| The map UI / buttons | `receiver/System Files/map.html` + `units_kml.py` routes |
| Decode / voice / NMEA feed | `receiver/System Files/traveler_pc.py`, `voice_ws.py`, `units_kml.py` |

All of these are this project's own files. Read the one you're touching in full, then edit it here — there is no other repo and nothing is synced in or out.

---

## What it is (one breath)

The **hardened, dedicated-appliance** build of Claude McNally's PC P25 Receiver — **one standalone project**. `receiver/` holds the decode + map code; `appliance/` + OS config makes a stripped Windows box **boot straight into service and serve itself** — its own Wi-Fi, autostart, OS hardening (never sleeps / surprise-reboots), self-heal. A crew powers it on and scans a QR; a phone gets the live fleet map — no router, no internet, no clicks.

**⚠ VOICE ARCHITECTURE FLIPPED at v3.24 (2026-11-29) — the biggest thing a resuming Claude must not get backwards.** The receiver no longer decodes voice or touches the sound card. Voice was handed to **dsd-fme** (a mature P25 decoder — Jim: its streaming voice is far clearer than our own vocoder ever was). The new shape: **one splitter program owns the sound card** (WASAPI exclusive) and fans identical raw PCM over **TCP 127.0.0.1:7355**; **dsd-fme** reads that socket for voice, and the **PC P25 receiver reads the same socket for GPS only** (the map + MY POSITION, the half it uniquely does). So if any record (a summary, the git history, an older note) says voice is decoded *inside* the receiver on `imbe_ota.exe` — that was **v3.23 and earlier**; it is **no longer true**. The ruling file `C:\Current Master Folder\Version Revision Notes.txt` is authoritative; `CURRENT VERSION` there wins over this doc if they ever disagree.

**Architecture:** self-contained. **No shared engine, no sealed code, no sibling repo, nothing synced in or out** — every file here is this project's own and is edited here. `receiver/` = decode + map code, `appliance/` + OS config = the boot / hotspot / hardening layer; that's just where things live, not a privilege boundary. Read a file in full before changing it (ordinary care on working code), one change at a time.

---

## Repo layout

```
receiver/            the decode + map code (this project's own; edit directly)
  Start Claude McNally P25 Receiver.bat
  System Files/      traveler_pc.py (decoder, serves NMEA :10110), units_kml.py (map :8080),
                     map.html + leaflet, garmin_usb.py / nmea_gps.py (self GPS),
                     voice_ws.py (audio :8081), combo_core.py (gate + 3s voice chunking),
                     imbe_decode.py (Python vocoder, fallback), imbe_ota.exe (compiled C
                     mbelib vocoder — the real engine), qr_svg.py, etc.
  voice_build/       mbelib C sources + "Build imbe_ota.bat" to (re)build imbe_ota.exe (gcc)
  Troubleshooting/   Check my setup.bat → self_check.py
  Maps/              drop .tpkx / .mbtiles here
appliance/           the appliance layer (this repo's work)
  Set up this box.bat  one-click provisioner (self-elevating → boot/provision.ps1)
  display/           P25Display — our lean WebView2 host (Program.cs, .csproj, Build bat)
  kiosk/             appliance_display.pyw — boot orchestrator (receiver + P25Display, NO Edge)
  boot/              provision.ps1, install_autostart.ps1, Install/Remove bats
  wifi/              stand_up_ap.ps1 (+ bat) — Wi-Fi AP bring-up (WinRT tethering, loopback)
  hardening/         Harden the power settings.bat
docs/                HARDENING_PLAN.md, appliance_roadmap (+ PDF), Running It as an Appliance.pdf,
                     Software & Security Assessment.pdf
.githooks/           pre-commit — OBSOLETE (old receiver-commit guard; ignore or delete)
JOURNAL.md           dated build history (reference)
```

**Ports (as of v3.24 de-audio):** `:8080` map server (receiver) · `:10110` NMEA/GPS feed (receiver) · `:7355` raw-PCM fan-out (the **splitter**, s16le mono 48k — read by dsd-fme for voice AND by the receiver for GPS). The receiver's own `:8081` voice WebSocket is **gone** (voice is dsd-fme's now). Config/state lives in `%LOCALAPPDATA%\P25Appliance\`.

**Everything is maintained here.** There is no other repo and nothing is synced in or out — `receiver/` and `appliance/` are both just this project's files.

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**Proven / shipped:** the one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (map + GPS) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. **Cold-boot no-uplink hotspot + map come up hands-off, proven on the tablet** (T2-D/E/F).

**CURRENT VERSION: v3.26** (built, **NOT yet proven on the box**) — the **self-healing splitter**. The one refinement deliberately held back from v3.25 (the tablet sound-card re-enumeration quirk) is now built into `P25 Voice Receiver\System Files\splitter.py`: the old one-shot `with stream: while True: sleep` became a **supervisor loop** (never exits under the box) with a **12 s silence watchdog** (the capture callback stamps `last_audio` every block; a healthy card always delivers open-squelch hiss, so 12 s of nothing = dead stream → close + reopen), and on every reopen it forces a fresh PortAudio bus scan (`sd._terminate()/_initialize()`) and **re-finds the card BY NAME** (`_resolve_by_name`), never the stale index (the `-9996` trap). WASAPI copy preferred; a forced `--device` is honored; it also now retries if the card isn't enumerated yet at boot. Banner prints `audio self-healing: on`. **ONLY `splitter.py` changed functionally** — everything above `pick_input` is byte-identical to v3.25 — and the 3 product version strings bumped 3.25→3.26 with it. The mechanism is the SAME watchdog proven in the receiver's `run_live` on 2026-11-28 (before v3.24 moved card ownership to the splitter); this ports it to where the card now lives. Both dsd-fme (voice) and the receiver (GPS/map) read the splitter's `:7355`, so this one fix keeps the whole box alive through a USB nap / sleep-wake / RF re-enumerate. **Status: bench build until the cable-yank test passes** — pull the sound-card USB mid-decode → expect `audio stream went silent (12s); reopening` → `re-scanned; input: <card>` → decode resumes, no restart. Per the ruling file, no public announce (README/site/Drive download pointer stay at v3.25) until it passes. Master folder v3.26 + the repo's `receiver/` copy of these 4 files are in sync.

**Also folded into v3.26 (2026-12-01) — CONFIG A, a wired-AP feed, for TESTING (not yet in the boot tasks).** Jim's call: feed an **external AP off the tablet's Ethernet** instead of using the tablet's internal Wi-Fi. The tablet runs **wired ICS** — loopback = public (the proven no-uplink anchor the hotspot already uses) → **Ethernet = private** — so it's the gateway + DHCP at **192.168.137.1 on the wire**, feeding a **Cudy AP3000** (base) or a **GL-MT3000** (micro) running in **Access Point mode with its own DHCP OFF**. Same subnet, same map IP, **same QR — nothing re-points** (that's why Config A, not Config B where the AP owns DHCP and the subnet/QR move). The AP's DHCP being off (one DHCP server = the tablet) is the one rule; double-DHCP is the classic failure. New in the v3.26 package: `Appliance Autostart\stand_up_ics_ethernet.ps1` (HNetCfg loopback→Ethernet, `$EthHint` picks the NIC if auto-find misses) + `Set up Ethernet AP (test).bat` (self-elevating run-once) + `Config A - Ethernet AP setup.pdf` (wiring + AP-mode sheet) in the folder root. **It's a RUN-ONCE MANUAL TEST** — turn the Mobile Hotspot OFF first, run the .bat, prove the wire serves 192.168.137.1 and a phone on the AP gets a lease + loads the map. Only AFTER that passes does the Ethernet task **replace** the Wi-Fi "P25 Appliance - AP" logon task (a later packaging step — do NOT rewire the boot tasks before the manual ICS test passes). The one archive note worth keeping: the proven no-uplink path (`Shared\Archive\Test_loopback_hotspot.ps1`) is the **WinRT loopback *hotspot*** (Wi-Fi); there was no prior *wired*-ICS script, so the HNetCfg loopback→Ethernet path is the genuinely-new, untested bit (it reuses the same loopback anchor, just points ICS at the wire).

**v3.25** (LAST PROVEN — 2026-11-29; per the ruling file) — the **ONE grand install**: the voice-free PC P25 receiver + the proven splitter + dsd-fme, all in one folder (Jim: "one happy folder"). **★ PROVEN LIVE ON THE TABLET 2026-11-29** (Jim: "total and complete success, pc and phone, perfect audio, qr code all worked"): Install autostart → reboot → boots hands-off to the full-screen map, splitter serves the audio, fleet + MY POSITION plot, dsd-fme voice clear, phone gets the same map by QR. v3.25 is intentionally **packaging + wiring only — nothing unproven ships** (Jim's call after the compaction). What's in it:
- **The receiver = the proven v3.24 code, byte-for-byte**, with ONLY the product version strings bumped 3.24→3.25 (`traveler_pc.py` VERSION, `traveler_launch.pyw` title, `map.html` title + bar). Still voice-free: reads the splitter socket `127.0.0.1:7355`, decodes **GPS only** (map + MY POSITION); voice is dsd-fme's. `units_kml.py` left the proven v3.24 (component VERSION 1.13, untouched).
- **`P25 Voice Receiver\`** subfolder (dropped in by Jim) = the **PROVEN splitter + `dsd-fme-portable`, untouched** — exactly as tested (splitter → dsd-fme, first clear voice off the air).
- **NEW top launcher `Start Claude McNally P25 Receiver.bat`** — the **manual-run / test path** (and the installer's folder-pointer; it is NOT what the appliance boots — see the install/boot landmine). Staggered: (1) **splitter first** (its own `Start Splitter.bat`, grabs the card exclusive, serves `:7355`); (2) **wait** until `:7355` is LISTENING; (3) **receiver** (`pythonw traveler_launch.pyw`, reads `:7355`); (4) **dsd-fme last on an ~8s delay**. Reuses the proven 7355-wait loop + the proven pythonw launch — new wiring only.
- **ORCHESTRATOR `Appliance Autostart\appliance_display.pyw` — the REAL appliance boot path, updated for de-audio.** This is what the *P25 Appliance - Receiver* logon task runs (`pythonw appliance_display.pyw "<System Files>"`). The prior orchestrator started only `units_kml.py` + `traveler_pc.py` and still assumed the decoder opened the card — so a de-audio boot had no splitter → dead map, no voice. v3.25's orchestrator starts the **splitter first** (serves `:7355`) → the receiver → **dsd-fme** (delayed), and moves the sound-card dep-check/device-pick onto the splitter. Required wiring, proven by the normal Install-autostart → reboot test.
- **DEFERRED, not shipped (unproven → later tested pass):** a hardened self-healing splitter (the `-9996` recovery), two reviewer fixes to the `:10110` feed plumbing, and a no-grace "NO RADIO FEED" alarm (would have touched `traveler_pc.py` + `units_kml.py`). All were sandbox-only; Jim's rule held — nothing unproven goes in.

Lives in `C:\Current Master Folder` (the sanctified folder — GitHub is RAM; the master folder + the ruling file always win). **The repo's `receiver/` + `appliance/` were synced to the shipped v3.25 de-audio source on 2026-11-30, then the v3.26 splitter + the 3 bumped version strings were mirrored in on the same day** (binaries `imbe_ota.exe` / `P25Display.exe` / the `dsd-fme-portable` tree + maps are gitignored — their source stays; the Drive `1fVdPJrd` folder is the runnable download, still at **v3.25** — the public download is NOT advanced until v3.26 proves out). So the repo source matches master folder v3.26 — but on any conflict the master folder still wins.

**v3.24** (prior) — the **voice-free / de-audio** receiver (now the base inside v3.25). Stopped opening the sound card or decoding voice; reads `:7355`, GPS only; GPS decode byte-for-byte untouched; `units_kml.py` untouched. Dead voice files (`imbe_ota.exe`, `voice_frames.py`, `voice_ws.py`, `imbe_decode.py`, `imbe_tables.py`, `voice_build\`) still sit in the folder, unreferenced (safe to delete).

**Receiver version progress (detail in `C:\Current Master Folder\Version Revision Notes.txt`, the single ruling file):**
- **v2.7** — Phone-button QR made a FIXED static PNG of `http://192.168.137.1:8080/`; never figures the LAN IP, so it can't show a 169.254.x.x off-grid. **Proven on the tablet + phone.**
- **v2.8** — appliance hardening: (1) the borderless full-screen window now minimizes to a real **taskbar button** and restores on click (`Program.cs` WS_EX_APPWINDOW + WS_MINIMIZEBOX + ShowInTaskbar → rebuilt `P25Display.exe`); (2) the display **auto-respawns ONLY on a crash** — a clean close (Alt+F4, exit 0) stands it down, a crash respawns with a 3-in-60s backoff cap, and the orchestrator is single-instanced (localhost:8099). Pattern confirmed against systemd `Restart=on-failure`+`StartLimitBurst`, supervisord `autorestart=unexpected`, k8s CrashLoopBackOff.
- **v2.9** — appliance hardening (T3-K): the orchestrator no longer pins the decoder to a once-computed sound-card index. When an input matches the decoder's name-hints (the normal field case — UFO202 / Sound Blaster both match), it passes **no `--device`**, so `traveler_pc` re-resolves the card **by name** every start → a decoder respawn after a USB re-enumeration can't reopen a stale index. A computed index is pinned only on a no-hint box (so it never hits the decoder's interactive prompt). Orchestrator-only; **no P25Display.exe rebuild**. **Proven on the tablet 2026-11-29** — survives sound-card disconnect/reconnect, phone good.
- **v3.0** — appliance hardening (T3-M): new `Appliance Autostart\harden_power.ps1` (idempotent, non-interactive re-assert of the power/USB hardening — never sleep/blank, **USB selective suspend OFF**, hibernate off, buttons = Do nothing, Fast Startup off, `chkntfs /d` for boot-time NTFS autocheck; logs to `%LOCALAPPDATA%\P25Appliance\harden_log.txt`). `install_autostart.ps1` registers a **3rd logon task "P25 Appliance - Harden"** (elevated, hidden) that runs it every boot, so a later update can't quietly re-enable USB selective suspend (the overnight-silent-decode trigger). Setup + boot-script only; **no P25Display.exe rebuild**. **PROVEN on the tablet 2026-11-29** — after reboot the `P25 Appliance - Harden` task was registered and ran at logon (`harden_log.txt` stamped `14:49:36 power/USB hardening re-asserted`), map + phone good.
- **v3.1** — two "device lost" alarms on the map (T3-L, trimmed to what MY POSITION can't already show: it's the box's own GPS + the serving chain, but it can't reveal a dead *radio audio* path or a lost *GPS*). The decoder (`traveler_pc.py`) now broadcasts its own health on the `:10110` feed like the `$PLKT,LINK` heartbeat: `$PLKT,AUDIO,UP/DOWN` (DOWN = sound card silent past the 12 s stall = lost) and `$PLKT,GPS,UP/DOWN` (DOWN = no self-GPS fix for 15 s; only when `--self-gps` is on AND a fix has been seen, so a no-GPS box never false-alarms). `units_kml.py` composes the alarm and `map.html` drops the existing red banner with the reason — **"⚠ SOUND CARD LOST" / "⚠ GPS LOST"** (combined if both). Each arms only after its first UP and clears on return. **Edited here directly.** **PROVEN on the tablet 2026-11-29** — sound-card pull tripped "⚠ SOUND CARD LOST" near-instant (a yank *errors* the stream, faster than the 12 s silence window) and cleared on replug; GPS unplug tripped "⚠ GPS LOST", held through the puck's cold-start re-acquire, and cleared when the fix returned.
- **v3.2** — STREAMING voice (combo_core.py). A long key-up is decoded + emitted in **~3 s pieces DURING** the transmission instead of only at de-key → audio starts in ~3 s, the >5 s latency is gone. Also fixed a **batch-framer sync-slip that TRUNCATED long (>5 s) transmissions** (a real ten-count decoded as ~6 s and quit; re-syncing every 3 s recovers the full count). **Voice-priority:** one radio talks at a time, so the only GPS during a key-up is the speaker's own fix — grab GPS once, then go voice-dedicated. A/B wav confirmed by Jim.
- **v3.21** — parking buffer (traveler_pc.py). v3.2 emitted each piece as a vocode BURST, so pushed straight to the browser they OVERLAPPED ("walked on each other"). Fix = vocode OFF the capture worker (`on_voice` enqueues; a voice thread vocodes + Rule #1 + parks the PCM) + a `_VoiceOut` pump that meters it out at a steady 100 ms rhythm. On the tablet it STILL lagged "nothing until done" — the pure-Python vocoder was too slow (→ v3.22).
- **v3.22** — COMPILED voice engine. Root cause of the tablet lag: the pure-Python IMBE vocoder runs ~0.3× realtime on a fast PC = **~1× on the N5100**, too slow to stream (pieces queued, drained only after de-key). Fix = the family's own C **mbelib** vocoder, built to `System Files\imbe_ota.exe` (MinGW-w64 gcc; `voice_build\Build imbe_ota.bat`). `traveler_pc._vocode()` pipes each piece through it (CREATE_NO_WINDOW; **loud Python fallback** if the exe is missing). Measured ~13× faster, ~50× realtime, energy-envelope **0.9992** vs Python (sounds identical), bad_frac 0.036 identical. Windows exe build + decode-verified on the box (QUALITY 504 18, clean 161280-byte PCM). (The `-static` worry was a false alarm — the exe already imports only KERNEL32 + UCRT; see the objdump-not-strings landmine.)
- **v3.23** — STORE-AND-FORWARD voice (the current build). v3.22 still streamed in 3s chunks and on the tablet dropped a number at each chunk SEAM ("everything but 8", boundary-dependent). Fix (Jim's "store and forward"): stop chunking — capture the WHOLE key-up, decode it once on de-key with a **trusted-middle tiling** decoder (`voice_frames.decode_voice_segment_tiled`): overlapping windows that each re-sync (track the radio↔sound-card clock drift that truncated long calls) but keep only their trusted middle, so every LDU lands in exactly one window that locked onto it — no seam, no double-count, alignment-independent. **Two rooms** (`combo_core.py`): the gate (Room 1) hands the stored clip to a decode thread (Room 2) on de-key and is instantly free, so capture never goes deaf; Room 2 does GPS-or-voice route → whole-key-up tiling decode → C vocode → **one contiguous PCM blob** to the browser (the `_VoiceOut` parking pump is DELETED — one clip, nothing to meter). Trade-off Jim chose: voice replays a beat AFTER de-key (stored then played), in exchange for every number clean. Sandbox-proven on the real capture: **60 LDU vs 55** for the old chunks, 96% clean, one 10.8s clip, feed()/gate 0.11s vs decode+vocode 1.6s (capture unblocked). **OPEN: live on-tablet run** — copy v3.23 to the tablet, re-run Install autostart on its Start .bat, reboot, key up a long count → expect the complete count, playback a beat after de-key. No P25Display.exe rebuild (Program.cs unchanged).
- **v3.24** — ★ **DE-AUDIO / voice-free receiver (CURRENT).** The receiver stops opening the sound card and stops decoding voice; input is the splitter socket `127.0.0.1:7355` (`traveler_pc.run_socket`, `--tap HOST[:PORT]`), GPS only. All sounddevice/WASAPI/voice-output code removed; `combo_core.py` GPS-only (voice branch + speaker ID gone); `map.html` Listen button + CURRENT SPEAKER banner removed; `traveler_launch.pyw` card-picker removed; Start bat install trimmed to numpy/scipy/pyserial. `units_kml.py` deliberately UNTOUCHED (GPS path safety) — its `$PLKT,AUDIO` line now means "splitter feed up/down". GPS decode byte-for-byte unchanged (Jim's hard rule). Sandbox-verified; live run with a splitter feeding 7355 is the field test. (Dead voice files remain in the folder, safe to delete.)
- **v3.25** — ★ **one grand install** (CURRENT; **PROVEN LIVE ON THE TABLET 2026-11-29** — PC + phone, voice, QR all worked). PC P25 + proven splitter + dsd-fme in one folder; the orchestrator boots splitter → receiver → dsd (and the top launcher does the same for a manual run). **Packaging + wiring only, nothing unproven:** the receiver is the proven v3.24 code with only version strings bumped; the splitter + dsd are untouched/proven; the launcher is the only new code. The hardened splitter, the two reviewer fixes, and the NO-RADIO-FEED alarm were **deferred** (unproven → later tested pass). See the Current-state block above for the full detail.
- **v3.26** — ★ **self-healing splitter** (CURRENT; built + sandbox-clean, **NOT yet proven on the box**). The first of v3.25's deferred refinements, landed. `P25 Voice Receiver\System Files\splitter.py`: supervisor loop (never exits under the box) + **12 s silence watchdog** (`last_audio` stamped every callback) + on reopen `sd._terminate()/_initialize()` bus re-scan and `_resolve_by_name` (re-find the card **by NAME**, not the stale `-9996` index); WASAPI copy preferred, forced `--device` honored; also retries if the card isn't enumerated yet at boot; banner prints `audio self-healing: on`. Everything above `pick_input` is byte-identical to v3.25; the 3 product version strings bumped with it; nothing else in the package touched. The watchdog is the one proven in the receiver's `run_live` on 2026-11-28, ported to the splitter (where v3.24 put card ownership). **OPEN: the cable-yank test on the tablet** (pull the card mid-decode → `silent (12s); reopening` → `re-scanned` → resume, no restart). The deferred **NO-RADIO-FEED alarm** + the two `:10110` reviewer fixes are still pending a later tested pass. No public announce until v3.26 proves out.

**Hardening status:**
1. **T2-D / T2-E / T2-F** — **DONE** (cold-boot no-uplink hotspot proven; unique SSID + shared password `thisistheway`; setup folder disposable).
2. **T2-G** (Phone QR) — **DONE** (v2.7 static PNG).
3. **T1-A** (local admin / auto-login) — **SKIPPED** by Jim ("I own the box", not worried).
4. **T3-H / T3-I / T3-J** (display respawn + guard + single-instance + backoff) — **DONE** (v2.8).
5. **T3-K** (drop stale `--device`; decoder re-resolves the card by name each start) — **DONE** (v2.9, proven).
6. **T3-M** (re-assert power/USB hardening every logon — the overnight-silent-decode trigger) — **DONE** (v3.0, proven — Harden task runs at logon, harden_log stamped).
7. **T3-L** — the part that matters most (device-lost visibility) is **DONE (v3.1, proven)**: red banner alarms **SOUND CARD LOST** + **GPS LOST** both fire and clear on the tablet, since MY POSITION already shows the serving chain alive but can't reveal a dead radio-audio path or lost GPS. The fuller "hotspot/clients badge + crew break-glass card" is still open/optional.
8. **Tier-4 polish** — alias XSS (receiver), BitLocker, posture items. Low impact on an airgapped box; last / open.

**Known decode nit (in `receiver/`):** CURRENT SPEAKER can miss the very first call on a viewer (`SPEAKER_HOLD_S=8.0` s + the 3s units poll race) — intermittent, self-corrects, low priority.

**How to test with Jim:** deliver each build as a whole folder to `C:\Shared` with one obvious self-elevating `.bat`; he copies it LOCAL on the tablet (never run from the `\\…\Shared` UNC path), and double-clicks. Bump the delivery-folder name on each changed redelivery (his rule: new distinct name for changed content).

---

## Next build — v3.27: VOICE TO THE REMOTE DEVICES  *(fully specced 2026-12-02, NOT built — prove v3.26 first, then build this. A fresh Claude can start from this section.)*

**Goal (Jim, 2026-12-02):** the fleet voice dsd-fme decodes must ALSO reach the phones/tablets/laptops on the Wi-Fi — today it only plays on the box ("heard right here, not streamed"). **No Listen button; audio is ON all the time, the crew uses their device volume.** Voice keeps playing on the box too — **both at once, the same one mixed fleet stream to everyone** (all confirmed by Jim).

**Design-target diagram = the live master.** Jim promoted this v3.27 drawing to the live master on 2026-12-02, so `docs/images/master_system_diagram.png` (source `docs_src/master_system_diagram.html`) ALREADY depicts the v3.27 target — it's the architecture/vision, and the **voice-to-devices path it shows is specced/BUILDING, not in the shipped v3.26** (box-local voice only). It adds a **loopback capture** (a WASAPI loopback that copies dsd-fme's decoded audio off the box's own output, 48 kHz PCM — a **serial tap of what's already playing, NOT a splitter**) and a **voice server** (`:8081`) that streams the voice out the Ethernet → Router → Wi-Fi to every device — devices read "map + pin + **voice**"; the box-local "Voice · on the box" path stays. It also shows an **optional Starlink on the Router's WAN** (dashed = optional; internet for the units + screen-share the map on Teams, box stays offline). **When v3.27 ships, the drawing already matches — just flip the cliff-notes/current-state wording from "building" to shipped.**

**How (all confirmed with Jim):**
- **The tap = WASAPI loopback** of dsd-fme's render output — built into Windows, **NO driver install**, and inherently non-destructive (the box keeps playing while we capture a copy). **Name it truthfully: it is a LOOPBACK CAPTURE / serial tap of the box's audio output, NOT a splitter** (dsd-fme → plays on the box → loopback copies that output → voice server). The one true *splitter* in the system is the `:7355` one that owns the sound card and fans the raw C4FM to dsd-fme + the decoder; do not reuse "splitter" for the voice tap (it confused the diagram once — Jim caught it 2026-12-02). Jim chose loopback over a VB-Audio Virtual Cable (no-install wins).
- **NEW `voice_server.py`** — one coherent program (anti-patchwork): WASAPI-loopback-capture dsd-fme's output **+** serve it as PCM over a WebSocket on **`:8081`**. **Fully ISOLATED** — own process, own port; if it dies, the map, GPS, and voice-on-the-box are untouched (same isolation wall as the splitter/decoder/directions). Likely lives beside the splitter in `P25 Voice Receiver\System Files\`.
- **`map.html`** — plays the stream via the Web Audio API, continuous, **NO dedicated control**.
  - ⚠ **BROWSER REALITY — do NOT fight it (this is the one thing a fresh Claude will waste a cycle on):** browsers will NOT start audio with zero user gesture (`AudioContext` starts *suspended*). So "always-on / no button" is delivered by **resuming the AudioContext + starting the stream on the crew's FIRST interaction with the page** (any `pointerdown`/`touchstart`/map pan). They always touch the map — they scanned a QR to open it and then pan/zoom — so audio starts invisibly on first touch and runs continuously after; **device volume is the only control.** Do NOT attempt true zero-gesture autoplay — it just stays silent. (Optional, default-OFF: a one-time auto-dismiss "tap the map to hear the fleet" hint. Jim said no button, so leave it off unless he asks.)
  - **Auto-reconnect** on a dropped socket.
- **This REVIVES the pre-v3.24 browser-voice pattern.** The receiver USED to stream its own decoded voice over a WebSocket on `:8081` with a `map.html` **Listen** button (removed at v3.24 when voice moved to dsd-fme; `:8081` is free again). The streaming server + Web-Audio playback + reconnect are **proven patterns in git history** — read them for knowledge, build clean. The two differences now: the source is **dsd-fme's output** (via loopback), and there is **no button** (first-touch autostart).
- **Orchestrator (`appliance_display.pyw`)** launches `voice_server.py` **after** dsd-fme (it needs dsd-fme's render device present). Boot order becomes: splitter → receiver → dsd-fme → **voice_server**.
- **Firewall:** open inbound TCP **`:8081`** in BOTH `stand_up_ap.ps1` (hotspot) AND `stand_up_ics_ethernet.ps1` (Config A). (Ports then: `:8080` map · `:8090` directions · `:8081` voice · `:10110` feed · `:7355` splitter PCM.)
- **Diagram + cliff-notes:** update them TOGETHER to the v3.27 shape (loopback capture + voice server + voice→devices) when it lands, matching the plan image; re-render with `docs_src/render_master.py`. (The top-of-file cliff-notes' PORTS/line for voice changes then.)

**Open detail to settle at build time (not a blocker):** pin which render device dsd-fme outputs to and loopback-capture that SAME endpoint (if the box exposes multiple render devices). dsd-fme's own UDP-audio output is a possible simpler tap worth a quick look, but **WASAPI loopback is the chosen no-dependency path.**

**Build procedure when Jim gives the go (after v3.26 proves), per the sanctified rule:** FREEZE v3.26 → clone to v3.27 → BUMP the 3 version strings → NOTE in Version Revision Notes → add `voice_server.py`, edit `map.html` (first-touch autostart + continuous play + reconnect) + the orchestrator + the two firewall scripts → deliver the whole folder to `C:\Shared` → **Jim proves it**: open the map on a phone, voice plays continuously (device volume controls it), the box still plays, and killing `voice_server.py` leaves the map/GPS running.

---

## Next capability — Offline driving directions on the map  *(the capture + display half is BUILT 2026-12-01; routing still DESIGNED)*

**Built so far (2026-12-01, in `appliance/directions/` + an additive layer in `map.html`):** the **Directions Capture** companion — the camera/decode + destination-display half of the chain below (stages 1–4 and the pin of stage 5). The dispatch side (the **Dispatch QR Broadcaster**, `dispatch/`) is also built + public. GMDS was reviewed and judged: its **decode kernel is good** (kept as a sealed module `qr_decode.py`, bit-faithful — the bright-screen ladder + the 3 coord regexes + the MacroDroid parse) but its **Google-Earth KML output was the wrong target**, so the shell was rebuilt clean. Companion = one coherent program (camera + sealed decode + an **isolated** `GET :8090/destination.json` feed, CORS-open); on a decode it serves the destination, and `map.html` polls it and shows one **gold destination pin** (additive; `units_kml.py` GPS path untouched; companion down → no pin, map unaffected). **Verified:** kernel vs the 4 GMDS test images + the Broadcaster's own QR (named + plain); the :8090 feed (empty/set/clear/404/CORS); the pin renders + clears on the real `map.html`. The Tk camera window is Jim's live test (no tkinter in the sandbox). Needs the firewall to allow inbound **TCP 8090** (like 8080) for phones on the hotspot to see the pin. **STILL DESIGN (not built): the routing itself** — Valhalla on-box turning the pin into a road line + turn-by-turn (stage 5's route). The capture side already carries everything the router needs.

**Master system diagram (live):** `docs/images/master_system_diagram.png` (source `docs_src/master_system_diagram.html`, Playwright-rendered, Jim's house theme; regenerate with `docs_src/render_master.py`). As of 2026-12-02 it depicts the **v3.27 target** (Jim's call): the directions path (Google Maps → QR Broadcaster → Teams → **optical air gap** → **Camera** → **Directions Capture** `:8090` → **pin** → Map server `:8080`), the audio split (**Splitter** `:7355` → **dsd-fme** voice on the box + **Decoder** → positions), the **voice-to-devices** path (**dsd-fme → Voice on the box → Loopback capture → Voice server `:8081`**, gold — *v3.27, BUILDING*), the **Config A wired egress** (Ethernet → Router AP → over Wi-Fi → devices, "map + pin + voice"), and an **optional Starlink** on the Router WAN (dashed). Legend: map & positions (blue), voice (gold), your own GPS (green), destination·by·QR (orange), audio in (grey). The master + the top-of-file cliff-notes move together; the voice-to-devices/Starlink parts are the only ones ahead of the shipped v3.26.

**The idea:** an operator picks a destination and the command map draws the **route to it** — the road line *and* the turn-by-turn ("drive 3.6 mi, turn left onto US-301 N") — computed **on the box, fully offline**. It turns the appliance from "where everyone is" into "where everyone is *and the way to the incident*."

**Why it's clean (the key insight):** run the routing engine **on the box**, and the "a phone can't be on the no-internet hotspot and pull data over LTE at the same time" problem evaporates. The *only* thing that has to cross from the (online) phone to the (offline) box is the **destination coordinate**, and it crosses as a **QR code the tablet camera reads** — an **optical air gap**, no shared network. The phone stays online, the box stays fully offline.

**The chain, 5 stages:**
1. **Copy the spot** — operator right-clicks (desktop) / long-presses (phone) the destination in Google Maps; the decimal `lat,lon` pops up; one tap copies it. *The coordinate is the whole payload — the phone does NOT need directions; the box computes them.*
2. **Make the QR** — MacroDroid on the phone wraps that coordinate into a QR on the screen.
3. **Optical air gap** — phone held up to the tablet camera; coordinates cross as light.
4. **Camera reads it** — tablet camera + OpenCV decode → `lat,lon`. **This half is already PROVEN** (GMDS, below).
5. **Route + show** — coordinate → Valhalla (offline) → road line + turns → drawn on `map.html`, served to every viewer; origin = **MY POSITION**.

**The capture half is DONE — Jim's GMDS QR Receiver (proven "Gold", handed over 2026-12-01).** `GMDS_QR_Receiver_v1_0_1_Gold_Hotfix` opens the Windows tablet camera (OpenCV) and robust-decodes a QR off a **bright phone screen** (`decode_qr_robust`: gamma / CLAHE / Otsu + exposure Darker/Brighter + duplicate suppression — the genuinely hard, already-solved part), parses MacroDroid JSON (`name`+`message`), and `extract_decimal_coordinates` pulls `lat,lon` three ways (labeled / `X,Y` / `X Y`). Google Maps' copied format `30.398317, -81.929422` already matches its `PAIR_COORD_RE`. **Its current output = a refreshing KML pin for Google Earth Pro.** → **The ONLY change for the appliance: redirect that output** — hand the `lat,lon` to the router/map instead of writing a Google-Earth pin. Reuse `decode_qr_robust` / `parse_macrodroid_qr` / `extract_decimal_coordinates` as a **sealed kernel** (anti-patchwork rule). *(GMDS is Jim's own tool; its canonical home is his, not this repo.)*

**The routing engine — Valhalla on Windows via pyvalhalla (RESEARCHED 2026-12-01):**
- **`pip install pyvalhalla`** — prebuilt **Win64** wheel (Python **3.12+**, abi3), **no Docker, no compiler**. MIT engine + ODbL OSM data (so we may draw routes on our own map). Valhalla's **Windows CI passes**; DATA_TOOLS (tile-build) + PYTHON_BINDINGS (route) are both Windows-supported — the docs hedge "not all functionality yet," so **verify the tile-build on the box**; fallback = build tiles once on Linux/Docker and **copy them over** (tiles are portable data, so the box can even ship with its region pre-built).
- **Build tiles once** from a Geofabrik `.osm.pbf`: `python -m valhalla valhalla_build_tiles -c valhalla.json <extract>.osm.pbf` → a tile dir / `valhalla_tiles.tar` beside the app.
- **Route:** `Actor(get_config(tile_extract="…/valhalla_tiles.tar")).route({"locations":[{lat,lon},{lat,lon}], "costing":"auto", "units":"miles"})` → `trip.legs[0].shape` (encoded polyline, **precision 6**) + `maneuvers[]` (`instruction`/`length`/`time`/`type`/`begin_shape_index`) + `trip.summary`. Raises `ValhallaError` on an impossible route — catch it to a clean "no route."

**The seam to wire (the only NEW build work):** a `routing.py` (load the Actor once at startup, sealed engine bolted in); a `GET /route?from=lat,lon&to=lat,lon` endpoint on `units_kml.py` (:8080); a "Route to…" action in `map.html` (decode the precision-6 polyline, draw a Leaflet line + labeled turn markers + the summary). Origin = MY POSITION / a tapped point / a unit's last fix. Per-viewer first; shared-to-all-viewers via the same `/units.json` path is the later upgrade.

**Honest gaps:** **no geocoding** (typed address → point is a *separate later module*; v1 routes to the copied coordinate / a tapped pin). **No live traffic** offline (road path + typical speeds only). Confirm the pyvalhalla wheel loads on the box's **Python 3.14** (one `pip install`; a 3.12 venv is the fallback).

**Design-session deliverables (in Jim's Downloads; source in the session scratchpad, NOT in this repo):** `Adding Offline Routing - Valhalla Integration Plan.pdf` (the precise 8-page plan) · `Directions System Pictogram v2.png` (the 5-stage flow) · the GMDS zip Jim handed over.

**Status: all DESIGN-stage — nothing built.** Fits the house rules: the GMDS decode = a proven sealed kernel to bolt in; the routing engine + endpoint + UI = clean new plumbing.

---

## Landmines — read before you touch the thing they name

- **★ THE INSTALL / BOOT PROCESS IS MANDATORY AND FIXED (10+ versions, unchanged) — know it before you touch any launcher or the orchestrator.** Deploy = the version folder lands on the tablet, then **Jim clicks `Appliance Autostart\Install autostart.bat`** (self-elevating → `install_autostart.ps1`). That installer asks him to pick the version's **Start `.bat`**, but it uses it **only to locate `…\System Files`** — it does NOT run it. It then copies the **orchestrator** (`appliance_display.pyw`), the AP script, the harden script and `P25Display.exe` into `%LOCALAPPDATA%\P25Appliance`, and registers **three logon tasks**: *P25 Appliance - AP* (hotspot), *P25 Appliance - Harden*, and *P25 Appliance - Receiver*. On reboot the box comes up hands-off. **The Receiver task runs `pythonw appliance_display.pyw "<System Files>"` — THE ORCHESTRATOR IS THE REAL BOOT PATH.** The Start `.bat` is never run at boot (it's just the folder-pointer for the installer + a manual-run convenience). **Consequence that bites: anything that must come up on boot has to be started BY THE ORCHESTRATOR.** A Start `.bat` that launches the splitter/dsd does nothing for the appliance. For the de-audio architecture (v3.24+), the orchestrator MUST start the **splitter first** (grab the card, serve `:7355`) → the receiver → **dsd-fme** (delayed), and the sound-card dep-check/device-pick belongs to the **splitter**, not the decoder (the decoder no longer opens the card). A resuming Claude that builds a clever Start `.bat` and thinks the appliance is done has missed this — it will boot to a dead map.
- **Everything here is this project's own code — edit any of it directly (no shared engine, no sealed files, no other repo).** `receiver/` is just the decode + map code; read a file in full before changing it (ordinary care on working code, Jim's anti-patchwork rule). If the stale `.githooks` pre-commit guard blocks a `receiver/` commit, it's obsolete — use `ALLOW_RECEIVER_SYNC=1` or delete `.githooks`.
- **UNC path trap:** a `.bat` run from `\\server\share` fails (`cd /d` → "CMD does not support UNC paths" → defaults to C:\Windows → relative lookups miss). Copy local first, or make the `.bat` UNC-safe with `pushd`/`popd`.
- **Windows Mobile Hotspot = ICS underneath** → the box IS the DHCP server + gateway at a fixed **`192.168.137.1`**; clients get `192.168.137.x`; map at `http://192.168.137.1:8080`.
- **No-uplink hotspot needs the loopback adapter.** With no internet, `GetInternetConnectionProfile()` is null and the hotspot won't start — so `stand_up_ap.ps1` hosts on the Microsoft KM-TEST Loopback Adapter. **Match it by driver description (`*KM-TEST Loopback*`) → adapter GUID, never by profile name** (it surfaces as "Ethernet 3"/"Unidentified network"). And **call `StartTethering` whenever the state is not `On`** — never gate on `==Off` (ICS reports `InTransition` right after the STEP 1 service restart, so an Off-only gate skips Start forever).
- **Phone drops a no-internet Wi-Fi for cellular** → "Stay connected / Always" + Auto-connect. The real fix is a captive-portal (decided against on Windows — use a dedicated AP).
- **A second GPS/NMEA device hijacks the serial-GPS auto-probe.** `nmea_gps.find_port` probes EVERY COM port and locks onto the first streaming NMEA. A tablet's built-in GPS (e.g. a u-blox "GPS/GNSS Location Sensor", `VID_1546`, on its own virtual COM port) can win that race, so the real Garmin (a serial-NMEA puck via a USB-serial adapter — shows as a generic `USB Serial Device (COMx)`, not labelled "Garmin") never gets read → **MY POSITION goes blank** (looks like a hardware/power regression). Fix: **disable the tablet's built-in GPS sensor in Device Manager**, then restart. Cleaner long-term: a `--gps-serial COMx` hint in `nmea_gps.py` so it doesn't auto-probe.
- **Power buttons / sleep are a hidden powercfg setting** — don't show in `/query`, confirm behaviorally. Buttons-subgroup `4f971e89-…`, power-button `7648efa3-…`, sleep-button `96996bc0-…` = 0. USB selective-suspend subgroup `2a737441-…` / setting `48e6b7a6-…` = 0 (the prime fix for the overnight silent-decode).
- **Tk GUI / Windows-only scripts can't be tested in this sandbox.** Logic-verify only; Jim's run on the tablet is the test. Lint `.ps1` for non-ASCII, `$var:` drive-colon traps, backtick-trailing-space, brace/paren balance before delivery (no PowerShell here to parse-check).
- **The .NET/WebView2 exe is built on JIM'S PC, not here** (proxy blocks .NET SDK / nuget / Ubuntu archives). Validate offline (XML parse, brace/paren balance, ASCII, member names vs docs); his build is the first real compile. `winget install Microsoft.DotNet.SDK.8` once, then `Build P25Display.bat`. **The built exe lives on Jim's main PC at `C:\Shared\P25 Display Build\out\P25Display.exe` (~72 MB, self-contained).** When you need to assemble a COMPLETE appliance package, `device_stage_files` that path into your workspace and bundle it — don't make Jim shuffle files or ship a half-package. (Pushing it back via the bridge needs the large-file path: `SendUserFile` to get a `fileUuid`, then `device_commit_files` with that `fileUuid` — a >25 MB `stagedPath` is rejected.)
- **WebView2 in WinForms has NO control-level `AcceleratorKeyPressed`** (WPF only). For keyboard, inject JS via `AddScriptToExecuteOnDocumentCreatedAsync` + handle `WebMessageReceived`. High-DPI via `Application.SetHighDpiMode`, not `app.manifest` (WFAC010). XML comments can't contain `--` (MSB4025).
- **The file-bridge re-sends the FIRST snapshot of a reused stagedPath** (cost 3 stale builds once): commit each changed file from a FRESH `/mnt/user-data/outputs/<unique>/` path and verify the on-disk size with `device_list_dir` before telling Jim to re-run. "written, no rejections" does NOT mean the new bytes landed.
- **Autostart re-point gotcha:** `Install autostart.bat`'s file picker defaults to the *last* folder used — easy to re-pick the OLD version's Start `.bat` by mistake. Navigate out to the new `vX.Y` folder and pick ITS Start `.bat`.
- **The display is OUR host or nothing — no Edge fallback, ever (Jim's rule).** A fallback re-admits the dependency the WebView2 host exists to remove AND hides a broken display. `launch_display()` fails loud by design.
- **The pure-Python IMBE vocoder (`imbe_decode.py`) is ~1× realtime on the N5100 — too slow to STREAM voice.** Long key-ups lagged to the end and dropped pieces. The real engine is the compiled C **mbelib** → `System Files\imbe_ota.exe` (sources + Build bat in `voice_build/`; reads imbe_fr frames on stdin, writes 8 kHz PCM on stdout, `QUALITY <total> <bad>` on stderr). `traveler_pc._vocode()` uses it, falls back loudly to Python if it's missing.
- **Build `imbe_ota.exe` with `-static -static-libgcc`** (the Build bat does). Build gcc = WinLibs MinGW-w64 (`winget install -e --id BrechtSanders.WinLibs.POSIX.UCRT`; it is x86_64 SEH, UCRT). **To check it's standalone, read the IMPORT TABLE, never `strings`:** `objdump -p imbe_ota.exe | findstr "DLL Name"` (or on Linux `objdump -p`) must list ONLY `KERNEL32.dll` + `api-ms-win-crt-*` (the UCRT, on every Win10/11) and NO `libgcc`. `strings` is a FALSE-POSITIVE trap — it finds the literal `"libgcc_s_dw2-1.dll"` embedded inside statically-linked libgcc as a vestigial string even when nothing dynamically imports it (cost a needless rebuild chase 2026-11-29). Plain C with no exceptions/threads doesn't need libgcc dynamically anyway, so the exe is standalone out of the box.
- **Voice streaming is three coupled stages — don't collapse them (combo_core.py + traveler_pc.py):** (1) combo_core emits the key-up in 3 s pieces during KEYED; (2) `on_voice` ENQUEUES frames and returns instantly — vocoding INLINE on the capture worker stalls the audio queue → "confused"/dropped; (3) a voice thread vocodes off-thread and a `_VoiceOut` parking pump meters PCM to the browser at a steady 100 ms rhythm — vocode comes out in bursts, metering stops them overlapping. `map.html` already schedules gaplessly on a playhead.
- **mbelib uses `rand()` for IMBE's unvoiced noise/phase**, so the Windows exe's PCM differs from Linux/Python at the sample level (corr ~0.92) — that's the codec's stochastic synthesis, NOT a bug; the energy envelope (what you hear) is 0.9992. Don't chase it.
- **Voice is OUT of the receiver as of v3.24 — do not "restore" it.** A resuming Claude reading the git history or an old summary will see voice decoded inside the receiver (`imbe_ota.exe`, store-and-forward, `voice_ws.py` on `:8081`) and may think that's the live design. It is NOT — v3.24 handed voice to dsd-fme via the splitter socket `:7355`. The git `receiver/` was synced to v3.25 de-audio on 2026-11-30 and then to the v3.26 splitter self-heal the same day (so `traveler_pc.py` reads the splitter socket, `map.html` has no Listen/CURRENT SPEAKER, and `splitter.py` is the self-healing build); the master folder + the ruling file still win on any conflict. Confirm `CURRENT VERSION` in `C:\Current Master Folder\Version Revision Notes.txt` before trusting any voice-architecture claim.
- **The master folder is sanctified; never edit the CURRENT version folder in place.** Build the NEW `vX.Y` folder (Jim moves the old one to Archive). Writing into the live/current folder corrupts it — this actually happened 2026-11-29 (I kept acting after Jim said "stop" and wrote into the working v3.24 folder; he had to restore it and stage a fresh v3.25). Two lessons, both load-bearing: **(a) ONE "stop" (or "hold on") halts everything IMMEDIATELY** — do not finish the in-flight action or fire another tool call; needing it repeated is a failure. **(b)** build v3.25 from the **restored master v3.24 on disk**, not from any stale workspace copy.
- **Keep it public-safe** — zero employer/agency reference; Jim's name is fine.

---

## Resume procedure

1. Clone; attach with push access (`add_repo`, `access: push`). Shallow clone — push with `git -c push.negotiate=true push`.
2. Do the **⛔ resume protocol** at the top of this file. Read this → the subsystem's files → then act. (The old `.githooks` engine guard is obsolete — ignore or delete it.)
3. `appliance/` = boot / OS layer, `receiver/` = decode + map code; **both editable here**, this is one standalone project. Test logic in the sandbox; hand hardware/Windows checks to Jim.
4. Depth: `docs/HARDENING_PLAN.md` (the work list), `JOURNAL.md` (history).

**Keep this file lean.** It holds the resume protocol, architecture, the NOW, the next designed capability, and landmines — nothing else. When a Current-state entry becomes history, move it to `JOURNAL.md`. A long CLAUDE.md gets skimmed, and a skimmed resume protocol is how bold Claudes break things. Version bumps per EDIT SESSION, not per edit; hold full packaging until a build is confirmed working on the tablet.
