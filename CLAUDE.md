# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** This file is the durable orientation: the resume
protocol, the architecture rule, the current state, and the landmines. The dated
build history is in **`JOURNAL.md`** (reference, not required reading). **Public
repo — keep this file public-safe** (no employer/agency names; Jim's own name is
fine).

---

## ⛔ RESUMING? READ THIS BEFORE YOU TOUCH ANYTHING.

If you are picking this up from a summary or a compaction, **you do not understand
this system yet** — no matter how oriented the summary made you feel. A summary is
**NOT a source of truth**: it over-weights whatever the last session was doing and
reads like marching orders. Jim's #1 pain is a resuming Claude who comes in bold
and breaks things it never took the time to learn. **Slow is correct.**

**Before you edit ANY file, do these four things, in order:**

1. **Turn on the engine guard:** `git config core.hooksPath .githooks`
   (blocks accidental commits to the sealed `receiver/` engine — see the architecture rule).
2. **Identify the layer** your change is in:
   - **`receiver/` = the SEALED decode engine**, copied verbatim from the sibling
     `PC-P25-Receiver-and-GPS-Map-Plotter`. **NEVER edit it for appliance work.** The guard will stop you.
   - **`appliance/` + OS config = where ALL appliance work goes.**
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
| GPS / MY POSITION | `receiver/System Files/nmea_gps.py` + `garmin_usb.py` + the u-blox landmine **(SEALED — read, don't edit)** |
| The map UI / buttons | `receiver/System Files/map.html` + `units_kml.py` routes **(SEALED)** |
| Decode / voice / NMEA feed | `receiver/System Files/traveler_pc.py`, `voice_ws.py`, `units_kml.py` **(SEALED — read only)** |

A change to anything **[SEALED]** is an engine change: it belongs in the sibling repo,
then re-synced here (see the architecture rule) — never hand-edited in `receiver/`.

---

## What it is (one breath)

The **hardened, dedicated-appliance** build of Claude McNally's PC P25 Receiver. The
receiver app is **sealed** (`receiver/` = the exact proven v2.6 package); this repo
wraps it in an **appliance layer** so a stripped Windows box **boots straight into
service and serves itself** — brings up its own Wi-Fi, autostarts, hardens the OS so
it never sleeps or surprise-reboots, and self-heals. A crew powers it on and scans a
QR; a phone gets the live fleet map — no router, no internet, no clicks.

- **v2.6 "lite install"** (sibling `PC-P25-Receiver-and-GPS-Map-Plotter`) = software you *launch and operate* on any PC. The pristine public flagship.
- **This repo (3.0)** = a *box that boots into service*. Dedicated, hands-off.

**Architecture rule (non-negotiable):** the decode engine stays **SHARED and SEALED**.
This repo = the **exact** v2.6 receiver + an **appliance layer wrapped around it**,
NOT a forked decoder. Engine fixes are made in the sibling and copied here **verbatim**
— never re-implemented. Appliance behavior lives in `appliance/` + OS config; a `.py`
in `receiver/` is never edited to add appliance behavior. (The pre-commit guard enforces this.)

---

## Repo layout

```
receiver/            the SEALED v2.6 receiver, copied verbatim (the shared engine)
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

**Sync discipline:** `receiver/` is a verbatim copy of the sibling's `Claude McNally P25 Receiver v2.6/`. When the sibling's engine advances, re-copy it here (commit with `ALLOW_RECEIVER_SYNC=1`) — do not hand-edit engine files.

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**Proven / shipped:** the V2 one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (decode + GPS + voice) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. Tier-1 silent-death fixes landed (durable log + heartbeat, dep install/verify, auto-login check). **T2-D** no-uplink hotspot (loopback adapter + verify/retry) and **T2-E** Wi-Fi identity (unique SSID + shared password) are proven on the tablet.

**Remaining hardening, in order (full detail + rationale in `docs/HARDENING_PLAN.md`):**
1. **T2-D (b)/(c)** — prove the hotspot on a real cold autostart boot with no Ethernet; decide whether to script the one-time loopback-adapter install. ⚠ **The no-uplink path depends on the Microsoft KM-TEST Loopback Adapter being installed once per box** (Device Manager → Add legacy hardware → Network adapters → Microsoft → Microsoft KM-TEST Loopback Adapter) — a current manual prerequisite. **This same test verifies T2-F:** run the one-click, delete the setup folder, unplug Ethernet, cold-boot → hotspot + map come up hands-off.
2. **T1-A durable** — dedicated LOCAL admin account + LSA auto-login so hands-off boot survives an MSA re-auth/update (today set by hand via netplwiz, fragile). The #1 silent-death risk if the box ever lands at a lock screen.
3. **T3-H / T3-I / T3-J** — respawn the display + guard a missing WebView2 Runtime; Job Object (kill-on-close) + single-instance the orchestrator; respawn backoff.
4. **Tier-4 polish** — alias XSS [SEALED], BitLocker, posture items. Low impact on an airgapped box; last.

**Done this pass:** **T2-E** (unique SSID + shared password `thisistheway`, proven) · **T2-F** (`install_autostart.ps1` copies `stand_up_ap.ps1` into `%LOCALAPPDATA%` and points the AP task there — setup folder now disposable; pending the cold-boot test above) · **T2-G** (the receiver's **Phone** button already serves a QR to the map server — researched end to end, no change; a sealed `lan_ip()` tweak only if it ever proves wrong off-grid).

**Live engine backlog (fix in the sibling, then re-sync `receiver/`):** CURRENT SPEAKER can miss the very first call on a viewer (`SPEAKER_HOLD_S=8.0` s + the 3s units poll race) — intermittent, self-corrects, low priority.

**How to test with Jim:** deliver each build as a whole folder to `C:\Shared` with one obvious self-elevating `.bat`; he copies it LOCAL on the tablet (never run from the `\\…\Shared` UNC path), and double-clicks. Bump the delivery-folder name on each changed redelivery (his rule: new distinct name for changed content).

---

## Landmines — read before you touch the thing they name

- **Never edit the decode engine to add appliance behavior.** Engine = sealed `receiver/System Files/*.py`, synced from the sibling. Appliance behavior goes in `appliance/` + OS config. The pre-commit guard blocks `receiver/` commits unless `ALLOW_RECEIVER_SYNC=1`.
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
