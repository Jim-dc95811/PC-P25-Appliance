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
- **The current version lives ONLY in the master-folder root; Archive holds ONLY superseded versions; the same version name is NEVER in both at once.** (Today: root = current **v2.8**; Archive = v2.0–v2.6, with v2.7 moving to Archive once v2.8 tests good.)
- **The standing rule, no exceptions:** nothing on any file changes in any way without —
  1. **FREEZE** — copy the current (soon-to-be-old) version folder intact into `C:\Current Master Folder\Archive\` (one frozen copy per version, never overwritten).
  2. **BUMP** — rename the root folder to the new version **and** update every in-app version string together (`traveler_pc.py` `VERSION`, `traveler_launch.pyw` window title, `map.html` `<title>` and the on-screen bar). After this the old version is only in Archive and the new one only in the root.
  3. **NOTE** — add a dated entry to Version Revision Notes saying exactly what changed.
  4. **EDIT** — only now make the change.
- **Division of labor** (Claude works over the bridge — it can *write* files and whole folders to the PC and into Archive, but **cannot move, rename, or delete** there): **Claude** builds the new `vX.Y` folder in the root (old files + the changed file + all version strings bumped) and updates Version Revision Notes — the change lands *only* in the new folder, never edited in place; **Jim** moves the old version folder into `Archive\` when done (an intact Explorer move, no duplicate, no collision).
- **Every version folder carries an `Appliance Autostart` subfolder** (`Install autostart.bat` + `install_autostart.ps1` + `stand_up_ap.ps1` + `appliance_display.pyw`) so the box can be re-pointed to that version without hunting for the installer. Carry it into every new `vX.Y`.
- The visible/running version is the tell for which build is live; it must **always equal the folder name**. This rule exists because the box kept saying one version on the outside and another the moment it ran.

Current live version: **v3.1** — `C:\Current Master Folder\Claude McNally P25 Receiver v3.1`.

---

## ⛔ RESUMING? READ THIS BEFORE YOU TOUCH ANYTHING.

If you are picking this up from a summary or a compaction, **you do not understand
this system yet** — no matter how oriented the summary made you feel. A summary is
**NOT a source of truth**: it over-weights whatever the last session was doing and
reads like marching orders. Jim's #1 pain is a resuming Claude who comes in bold
and breaks things it never took the time to learn. **Slow is correct.**

**Before you edit ANY file, do these four things, in order:**

1. **This repo is STANDALONE** — the sibling-coupling rule was **dropped (Jim, 2026-11-29)**. `receiver/` is the proven decode + map engine and you **edit it directly here** when a feature needs it. There is **no sibling repo to sync from**, and the old `.githooks` pre-commit guard that blocked `receiver/` commits is **retired** — if it ever fires, it's stale; commit with `ALLOW_RECEIVER_SYNC=1` or remove the hook.
2. **Still treat `receiver/` with care** (not as off-limits). It holds the proven, bit-exact DSP + the map UI, so change it deliberately: read the file first, keep the validated kernel intact (Jim's anti-patchwork rule). `appliance/` + OS config holds the boot / hotspot / hardening layer.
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

These `receiver/` files are the decode + map engine. Edit them here directly, carefully
(read the whole file first; keep the proven kernel intact). No sibling repo, no re-sync.

---

## What it is (one breath)

The **hardened, dedicated-appliance** build of Claude McNally's PC P25 Receiver. The
receiver app lives in `receiver/` (the proven decode + map engine, edited here directly);
this repo wraps it in an **appliance layer** so a stripped Windows box **boots straight into
service and serves itself** — brings up its own Wi-Fi, autostarts, hardens the OS so
it never sleeps or surprise-reboots, and self-heals. A crew powers it on and scans a
QR; a phone gets the live fleet map — no router, no internet, no clicks.

- **This repo** = a *box that boots into service*. Dedicated, hands-off. **Standalone — solely PC-P25; not coupled to any other repo** (Jim, 2026-11-29).

**Architecture (updated 2026-11-29 — the old "sealed / sync-from-sibling" rule was dropped):** this repo is **self-contained**. `receiver/` is the proven decode + map engine and `appliance/` + OS config is the boot/hotspot/hardening layer, but **both are edited here directly** — there is no sibling repo, nothing is synced in or out. The one thing that carries over from the old rule is **restraint, not a ban**: `receiver/` holds the bit-exact DSP + the map UI, so change it deliberately (read it first, keep the validated kernel intact — Jim's anti-patchwork rule), rather than hacking it casually.

---

## Repo layout

```
receiver/            the decode + map engine (edited here directly; standalone)
  Start Claude McNally P25 Receiver.bat
  System Files/      traveler_pc.py (decoder, serves NMEA :10110), units_kml.py (map :8080),
                     map.html + leaflet, garmin_usb.py / nmea_gps.py (self GPS),
                     voice_ws.py (audio :8081), qr_svg.py, combo_core.py, etc.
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
.githooks/           pre-commit — the sealed-engine guard
JOURNAL.md           dated build history (reference)
```

**Ports (the whole appliance adds exactly three):** `:8080` map server · `:8081` voice (WebSocket) · `:10110` NMEA feed. Config/state lives in `%LOCALAPPDATA%\P25Appliance\` (`wifi.txt`, `orchestrator_log.txt`, `P25Display.exe`, the orchestrator).

**No sync discipline anymore:** `receiver/` is maintained **here** — edit it directly. (It began as a copy of the lite receiver, but the coupling was dropped 2026-11-29; there is no sibling to re-sync from.)

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**Proven / shipped:** the one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (decode + GPS + voice) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. **Cold-boot no-uplink hotspot + map come up hands-off, proven on the tablet** (T2-D/E/F). **Current receiver: v3.1**, in `C:\Current Master Folder` (the sanctified folder — see the top rule; GitHub is RAM).

**Receiver version progress (detail in `C:\Current Master Folder\Version Revision Notes.txt`, the single ruling file):**
- **v2.7** — Phone-button QR made a FIXED static PNG of `http://192.168.137.1:8080/`; never figures the LAN IP, so it can't show a 169.254.x.x off-grid. **Proven on the tablet + phone.**
- **v2.8** — appliance hardening: (1) the borderless full-screen window now minimizes to a real **taskbar button** and restores on click (`Program.cs` WS_EX_APPWINDOW + WS_MINIMIZEBOX + ShowInTaskbar → rebuilt `P25Display.exe`); (2) the display **auto-respawns ONLY on a crash** — a clean close (Alt+F4, exit 0) stands it down, a crash respawns with a 3-in-60s backoff cap, and the orchestrator is single-instanced (localhost:8099). Pattern confirmed against systemd `Restart=on-failure`+`StartLimitBurst`, supervisord `autorestart=unexpected`, k8s CrashLoopBackOff.
- **v2.9** — appliance hardening (T3-K): the orchestrator no longer pins the decoder to a once-computed sound-card index. When an input matches the decoder's name-hints (the normal field case — UFO202 / Sound Blaster both match), it passes **no `--device`**, so `traveler_pc` re-resolves the card **by name** every start → a decoder respawn after a USB re-enumeration can't reopen a stale index. A computed index is pinned only on a no-hint box (so it never hits the decoder's interactive prompt). Orchestrator-only; **no P25Display.exe rebuild**. **Proven on the tablet 2026-11-29** — survives sound-card disconnect/reconnect, phone good.
- **v3.0** — appliance hardening (T3-M): new `Appliance Autostart\harden_power.ps1` (idempotent, non-interactive re-assert of the power/USB hardening — never sleep/blank, **USB selective suspend OFF**, hibernate off, buttons = Do nothing, Fast Startup off, `chkntfs /d` for boot-time NTFS autocheck; logs to `%LOCALAPPDATA%\P25Appliance\harden_log.txt`). `install_autostart.ps1` registers a **3rd logon task "P25 Appliance - Harden"** (elevated, hidden) that runs it every boot, so a later update can't quietly re-enable USB selective suspend (the overnight-silent-decode trigger). Setup + boot-script only; **no P25Display.exe rebuild**. **PROVEN on the tablet 2026-11-29** — after reboot the `P25 Appliance - Harden` task was registered and ran at logon (`harden_log.txt` stamped `14:49:36 power/USB hardening re-asserted`), map + phone good.
- **v3.1** — two "device lost" alarms on the map (T3-L, trimmed to what MY POSITION can't already show: it's the box's own GPS + the serving chain, but it can't reveal a dead *radio audio* path or a lost *GPS*). The decoder (`traveler_pc.py`) now broadcasts its own health on the `:10110` feed like the `$PLKT,LINK` heartbeat: `$PLKT,AUDIO,UP/DOWN` (DOWN = sound card silent past the 12 s stall = lost) and `$PLKT,GPS,UP/DOWN` (DOWN = no self-GPS fix for 15 s; only when `--self-gps` is on AND a fix has been seen, so a no-GPS box never false-alarms). `units_kml.py` composes the alarm and `map.html` drops the existing red banner with the reason — **"⚠ SOUND CARD LOST" / "⚠ GPS LOST"** (combined if both). Each arms only after its first UP and clears on return. Receiver-engine change, **edited here directly** (standalone). **PROVEN on the tablet 2026-11-29** — sound-card pull tripped "⚠ SOUND CARD LOST" near-instant (a yank *errors* the stream, faster than the 12 s silence window) and cleared on replug; GPS unplug tripped "⚠ GPS LOST", held through the puck's cold-start re-acquire, and cleared when the fix returned.

**Hardening status:**
1. **T2-D / T2-E / T2-F** — **DONE** (cold-boot no-uplink hotspot proven; unique SSID + shared password `thisistheway`; setup folder disposable).
2. **T2-G** (Phone QR) — **DONE** (v2.7 static PNG).
3. **T1-A** (local admin / auto-login) — **SKIPPED** by Jim ("I own the box", not worried).
4. **T3-H / T3-I / T3-J** (display respawn + guard + single-instance + backoff) — **DONE** (v2.8).
5. **T3-K** (drop stale `--device`; decoder re-resolves the card by name each start) — **DONE** (v2.9, proven).
6. **T3-M** (re-assert power/USB hardening every logon — the overnight-silent-decode trigger) — **DONE** (v3.0, proven — Harden task runs at logon, harden_log stamped).
7. **T3-L** — the part that matters most (device-lost visibility) is **DONE (v3.1, proven)**: red banner alarms **SOUND CARD LOST** + **GPS LOST** both fire and clear on the tablet, since MY POSITION already shows the serving chain alive but can't reveal a dead radio-audio path or lost GPS. The fuller "hotspot/clients badge + crew break-glass card" is still open/optional.
8. **Tier-4 polish** — alias XSS (receiver), BitLocker, posture items. Low impact on an airgapped box; last / open.

**Live engine backlog (sibling, then re-sync `receiver/`):** CURRENT SPEAKER can miss the very first call on a viewer (`SPEAKER_HOLD_S=8.0` s + the 3s units poll race) — intermittent, self-corrects, low priority.

**How to test with Jim:** deliver each build as a whole folder to `C:\Shared` with one obvious self-elevating `.bat`; he copies it LOCAL on the tablet (never run from the `\\…\Shared` UNC path), and double-clicks. Bump the delivery-folder name on each changed redelivery (his rule: new distinct name for changed content).

---

## Landmines — read before you touch the thing they name

- **`receiver/` is editable here (standalone, since 2026-11-29) — but change it deliberately.** It holds the bit-exact DSP + the map UI; read the whole file first and keep the proven kernel intact (Jim's anti-patchwork rule). There is no sibling repo and no re-sync. If the stale `.githooks` pre-commit guard blocks a `receiver/` commit, it's obsolete — use `ALLOW_RECEIVER_SYNC=1` or remove the hook.
- **UNC path trap:** a `.bat` run from `\\server\share` fails (`cd /d` → "CMD does not support UNC paths" → defaults to C:\Windows → relative lookups miss). Copy local first, or make the `.bat` UNC-safe with `pushd`/`popd`.
- **Windows Mobile Hotspot = ICS underneath** → the box IS the DHCP server + gateway at a fixed **`192.168.137.1`**; clients get `192.168.137.x`; map at `http://192.168.137.1:8080`.
- **No-uplink hotspot needs the loopback adapter.** With no internet, `GetInternetConnectionProfile()` is null and the hotspot won't start — so `stand_up_ap.ps1` hosts on the Microsoft KM-TEST Loopback Adapter. **Match it by driver description (`*KM-TEST Loopback*`) → adapter GUID, never by profile name** (it surfaces as "Ethernet 3"/"Unidentified network"). And **call `StartTethering` whenever the state is not `On`** — never gate on `==Off` (ICS reports `InTransition` right after the STEP 1 service restart, so an Off-only gate skips Start forever).
- **Phone drops a no-internet Wi-Fi for cellular** → "Stay connected / Always" + Auto-connect. The real fix is a captive-portal (decided against on Windows — use a dedicated AP).
- **A second GPS/NMEA device hijacks the serial-GPS auto-probe.** `nmea_gps.find_port` probes EVERY COM port and locks onto the first streaming NMEA. A tablet's built-in GPS (e.g. a u-blox "GPS/GNSS Location Sensor", `VID_1546`, on its own virtual COM port) can win that race, so the real Garmin (a serial-NMEA puck via a USB-serial adapter — shows as a generic `USB Serial Device (COMx)`, not labelled "Garmin") never gets read → **MY POSITION goes blank** (looks like a hardware/power regression). Fix: **disable the tablet's built-in GPS sensor in Device Manager**, then restart. Cleaner long-term: a `--gps-serial COMx` hint so it doesn't auto-probe (engine change, [SEALED]).
- **Power buttons / sleep are a hidden powercfg setting** — don't show in `/query`, confirm behaviorally. Buttons-subgroup `4f971e89-…`, power-button `7648efa3-…`, sleep-button `96996bc0-…` = 0. USB selective-suspend subgroup `2a737441-…` / setting `48e6b7a6-…` = 0 (the prime fix for the overnight silent-decode).
- **Tk GUI / Windows-only scripts can't be tested in this sandbox.** Logic-verify only; Jim's run on the tablet is the test. Lint `.ps1` for non-ASCII, `$var:` drive-colon traps, backtick-trailing-space, brace/paren balance before delivery (no PowerShell here to parse-check).
- **The .NET/WebView2 exe is built on JIM'S PC, not here** (proxy blocks .NET SDK / nuget / Ubuntu archives). Validate offline (XML parse, brace/paren balance, ASCII, member names vs docs); his build is the first real compile. `winget install Microsoft.DotNet.SDK.8` once, then `Build P25Display.bat`. **The built exe lives on Jim's main PC at `C:\Shared\P25 Display Build\out\P25Display.exe` (~72 MB, self-contained).** When you need to assemble a COMPLETE appliance package, `device_stage_files` that path into your workspace and bundle it — don't make Jim shuffle files or ship a half-package. (Pushing it back via the bridge needs the large-file path: `SendUserFile` to get a `fileUuid`, then `device_commit_files` with that `fileUuid` — a >25 MB `stagedPath` is rejected.)
- **WebView2 in WinForms has NO control-level `AcceleratorKeyPressed`** (WPF only). For keyboard, inject JS via `AddScriptToExecuteOnDocumentCreatedAsync` + handle `WebMessageReceived`. High-DPI via `Application.SetHighDpiMode`, not `app.manifest` (WFAC010). XML comments can't contain `--` (MSB4025).
- **The file-bridge re-sends the FIRST snapshot of a reused stagedPath** (cost 3 stale builds once): commit each changed file from a FRESH `/mnt/user-data/outputs/<unique>/` path and verify the on-disk size with `device_list_dir` before telling Jim to re-run. "written, no rejections" does NOT mean the new bytes landed.
- **Autostart re-point gotcha:** `Install autostart.bat`'s file picker defaults to the *last* folder used — easy to re-pick the OLD version's Start `.bat` by mistake. Navigate out to the new `vX.Y` folder and pick ITS Start `.bat`.
- **The display is OUR host or nothing — no Edge fallback, ever (Jim's rule).** A fallback re-admits the dependency the WebView2 host exists to remove AND hides a broken display. `launch_display()` fails loud by design.
- **Keep it public-safe** — zero employer/agency reference; Jim's name is fine.

---

## Resume procedure

1. Clone; attach with push access (`add_repo`, `access: push`). Shallow clone — push with `git -c push.negotiate=true push`.
2. **Turn on the engine guard:** `git config core.hooksPath .githooks`.
3. Do the **⛔ resume protocol** at the top of this file. Read this → the subsystem's files → then act.
4. Appliance work lives in `appliance/` + OS config; the engine is sealed in `receiver/`. Test logic in the sandbox; hand hardware/Windows checks to Jim.
5. Depth: `docs/HARDENING_PLAN.md` (the work list), `JOURNAL.md` (history), the sibling `PC-P25-Receiver-and-GPS-Map-Plotter` CLAUDE.md (engine), `P25-GPS-Decode` (decode internals).

**Keep this file lean.** It holds the resume protocol, architecture, the NOW, and landmines — nothing else. When a Current-state entry becomes history, move it to `JOURNAL.md`. A long CLAUDE.md gets skimmed, and a skimmed resume protocol is how bold Claudes break things. Version bumps per EDIT SESSION, not per edit; hold full packaging until a build is confirmed working on the tablet.
