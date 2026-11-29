# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** This file is the durable orientation: the resume
protocol, the architecture rule, the current state, and the landmines. The dated
build history is in **`JOURNAL.md`** (reference, not required reading). **Public
repo — keep this file public-safe** (no employer/agency names; Jim's own name is
fine).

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

Current live version: **v3.23** — `C:\Current Master Folder\Claude McNally P25 Receiver v3.23` (delivered + sandbox-proven; live on-tablet run PENDING). Jim moves v3.22 to Archive.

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

**Ports (the whole appliance adds exactly three):** `:8080` map server · `:8081` voice (WebSocket) · `:10110` NMEA feed. Config/state lives in `%LOCALAPPDATA%\P25Appliance\` (`wifi.txt`, `orchestrator_log.txt`, `P25Display.exe`, the orchestrator).

**Everything is maintained here.** There is no other repo and nothing is synced in or out — `receiver/` and `appliance/` are both just this project's files.

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**Proven / shipped:** the one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (decode + GPS + voice) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. **Cold-boot no-uplink hotspot + map come up hands-off, proven on the tablet** (T2-D/E/F). **Current receiver: v3.23** — STORE-AND-FORWARD voice: the whole key-up is captured and decoded once on de-key with a trusted-middle tiling decoder (recovers the full count with no chunk-seam number drops), on the compiled C vocoder; in `C:\Current Master Folder` (the sanctified folder — see the top rule; GitHub is RAM).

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

## Landmines — read before you touch the thing they name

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
- **Keep it public-safe** — zero employer/agency reference; Jim's name is fine.

---

## Resume procedure

1. Clone; attach with push access (`add_repo`, `access: push`). Shallow clone — push with `git -c push.negotiate=true push`.
2. Do the **⛔ resume protocol** at the top of this file. Read this → the subsystem's files → then act. (The old `.githooks` engine guard is obsolete — ignore or delete it.)
3. `appliance/` = boot / OS layer, `receiver/` = decode + map code; **both editable here**, this is one standalone project. Test logic in the sandbox; hand hardware/Windows checks to Jim.
4. Depth: `docs/HARDENING_PLAN.md` (the work list), `JOURNAL.md` (history).

**Keep this file lean.** It holds the resume protocol, architecture, the NOW, and landmines — nothing else. When a Current-state entry becomes history, move it to `JOURNAL.md`. A long CLAUDE.md gets skimmed, and a skimmed resume protocol is how bold Claudes break things. Version bumps per EDIT SESSION, not per edit; hold full packaging until a build is confirmed working on the tablet.
