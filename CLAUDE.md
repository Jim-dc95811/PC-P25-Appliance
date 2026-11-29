# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** Read this first if you're picking up this repo. It's the fast orientation; the product/engine depth lives in the sibling repos (below).

> **PUBLIC repo — keep this file public-safe** (strip any employer/agency names; Jim's own name and GitHub handle are fine). **Precedence:** live code/files win over this prose; then this file. A compacted/auto-summary of a prior session is NOT a source of truth — re-read **Current state** from the live repo first.

---

## What it is (one breath)

The **hardened, dedicated-appliance** build of Claude McNally's PC P25 Receiver. The receiver app itself is unchanged and **sealed** (`receiver/` = the exact proven v2.6 package); this repo wraps it in an **appliance layer** so a stripped Windows box **boots straight into service and serves itself** — brings up its own Wi-Fi, autostarts, hardens the OS so it never sleeps or surprise-reboots, and self-heals. A crew powers it on and scans a QR; a phone gets the live fleet map, no router, no internet, no clicks.

**The split (Jim, 2026-11-28):**
- **v2.6 "lite install"** (sibling repo `PC-P25-Receiver-and-GPS-Map-Plotter`) = software you *launch and operate* on any PC. Stays pristine/stable, the public flagship.
- **This repo = the appliance line (3.0)** = a *box that boots into service*. Dedicated, hands-off.

**Architecture rule (non-negotiable):** the decode engine stays **SHARED and SEALED** — this repo = the **exact** v2.6 receiver + an **appliance layer wrapped around it**, NOT a forked decoder. Engine fixes made in the sibling fold into `receiver/` verbatim. This is Jim's "reuse the validated kernel, don't patchwork" rule. The appliance work is all in `appliance/` and in OS config; never edit the decode `.py` files to add appliance behavior.

---

## Repo layout

```
receiver/            the SEALED v2.6 receiver, copied verbatim (the shared engine)
  Start Claude McNally P25 Receiver.bat
  System Files/      traveler_pc.py (OTA decoder, serves :10110), units_kml.py (map :8080),
                     map.html + leaflet, garmin_usb.py (self GPS), voice_* (:8081), combo_core, etc.
  Troubleshooting/   Check my setup.bat → self_check.py
  Maps/              drop .tpkx / .mbtiles here
  *.pdf / *.md       User Guide, Hardware & Setup Reference
appliance/           the NEW appliance layer (this repo's actual work)
  wifi/              bringup_wifi.ps1 (+ .bat) — PROVEN hotspot bring-up (WinRT tethering)
  README.md          the hardening doctrine + build order
docs/                appliance-level docs that ship with 3.0
  Running It as an Appliance.pdf
  Software & Security Assessment.pdf
```

**Sync discipline:** `receiver/` is a verbatim copy of the sibling's `Claude McNally P25 Receiver v2.6/`. When the sibling's engine advances, re-copy it here — do not hand-edit engine files in this repo.

---

## Current state  *(update this when it changes)*

**2026-11-28 (night) — FULL APPLIANCE BOOT PROVEN (kiosk) + audio self-healing engine fix.** Boot-into-service with the clean full-screen kiosk is DONE: `appliance/kiosk/appliance_display.pyw` (the orchestrator) launches the sealed receiver's map server + decoder windowless (exactly as the receiver's own launcher does) then opens the map as one Edge `--kiosk` full-screen window (isolated profile) — no Tk control window, no tab — and auto-respawns a service if it dies. `install_autostart.ps1` runs the orchestrator for the "Receiver" logon task (orchestrator copied to `%LOCALAPPDATA%\P25Appliance`, receiver path derived from the picked Start .bat). **PROVEN on the tablet:** cold reboot → auto-login → hotspot → straight to the full-screen map, hands-off. (pywebview was tried for a custom viewer and ABANDONED — locked the tablet on Python 3.14; Edge `--kiosk` is the robust display.)
  - **Kiosk display landmines:** use `127.0.0.1` not `localhost` (localhost can resolve to IPv6 ::1; the map server binds IPv4 0.0.0.0). Edge `--kiosk URL --edge-kiosk-type=fullscreen --no-first-run --user-data-dir=%LOCALAPPDATA%\P25Kiosk` = chrome-less single window, isolated profile (no tab pile-up). Exit = Alt+F4 (Esc/F11 locked out). The map server must be running for the kiosk to show anything — killing python in Task Manager stops the receiver too.
  - **AUDIO DROP root-caused + FIXED (engine, synced from sibling).** Field decode cut out: the UFO202 (on Jim's powered StarTech ST4200USBM hub — NOT a port-power issue) intermittently re-enumerates on USB, and **PortAudio caches its device list at init**, so the old index goes invalid (`-9996`) and a re-query returns the stale list — the existing retry loop reopened against it and looped forever. Fix in `traveler_pc.py` `run_live`: on a stream error, `sd._terminate()+_initialize()` to force a fresh bus scan, re-find the card by name, reopen (~3s self-heal); plus a **silent-stream watchdog** (no callback for 12s → reopen) that also covers the overnight "alive but silent" case. Prints `audio self-healing: on`. Confirmed via PortAudio's own hotplug tracker (device list fixed at `Pa_Initialize`, released refresh = terminate+init). Synced into `receiver/System Files/traveler_pc.py`. **PROVEN on the bench 2026-11-28:** pulled the UFO202 mid-decode → `audio stream went silent (12s); reopening` → `re-scanned` → `EXCLUSIVE` → decoding resumed on its own, no restart (recovered via the silent-stream watchdog path). (Note: the normal receiver's Tk control "little box" stops everything on Alt+F4 by design — 'closing this window stops the receiver'; the appliance kiosk has no such box, Alt+F4 only closes the display.)

**2026-11-28 (eve) — ★ ACCEPTANCE TEST PASSED: survives a hard power-kill, cold-boots to working hands-off.** Forced a dirty power-off (power-button hold ~15-20 s), powered back on untouched → auto-login → Wi-Fi up → receiver + maps, no touches. The doctrine's defining test — this box is field-grade. Also hardened power/sleep **buttons to "Do nothing"** (power button was set to Sleep; a short press had slept the box — our idle-sleep pin doesn't stop a deliberate button press). Button-action is a *hidden* powercfg setting so it doesn't show in `/query` verify — confirm behaviorally. GUIDs: buttons subgroup `4f971e89-eebd-4455-a8de-9e59040e7347`, power button `7648efa3-dd9c-4e3e-b566-50f929386280`, sleep button `96996bc0-ad50-47ec-923b-6f41874dd9eb`, value 0. **Sleep/wake now recovers** (box slept via button earlier, woke back to running) — consistent with USB-suspend-off fixing the overnight silent-decode. **BROWSER TABS ACCUMULATE across boots** (1→2→3, one per reboot): Edge "continue where you left off" restores the whole prior session + our launcher's one map tab. Stop-gap = Edge → When Edge starts → "Open the New tab page". Real fix = **kiosk mode** (single full-screen app window, no tabs/restore) — the next feature; likely needs the browser-launch changed to Edge `--app`/`--kiosk` mode, done in the sibling engine + re-synced (don't hand-edit `receiver/`).

**2026-11-28 (eve) — POWER STATE PINNED + PROVEN.** `appliance/hardening/Harden the power settings.bat` (pure `powercfg`+`reg`, self-elevating) applied clean: sleep timeout AC/DC `0x00000000`, USB selective suspend AC/DC `0x00000000` (disabled), hibernate removed, Fast Startup off (`HiberbootEnabled=0`). This tablet's firmware exposes **no S-sleep states at all** (modern-standby box) — it physically can't sleep. **USB selective suspend off is the prime fix for the overnight silent-decode** (long-idle sound-card USB nap) — on the appliance we apply it rather than chase the catch; the sibling can still diagnose the root cause on another box. USB GUIDs: subgroup `2a737441-1930-4402-8d77-b2bebba308a3`, setting `48e6b7a6-50f5-4782-a5d4-53bb8f07e226`, value 0.

**2026-11-28 (eve) — FULL HANDS-OFF BOOT PROVEN (autostart + auto-login).** Cold reboot → auto-login to desktop → hotspot up → receiver + maps, zero touches, phone auto-connected. **Auto-login path on an MSA box:** Settings → Accounts → Sign-in options → turn OFF "only allow Windows Hello sign-in for Microsoft accounts" (reveals the netplwiz checkbox) → `netplwiz` → uncheck "Users must enter a user name and password" → enter the MSA password. Kept the existing MSA account (no new account), so the autostart tasks already registered under that user keep working — no re-install. (A dedicated local admin account is still a later hardening option but was NOT needed for auto-login.) The 2-tab browser quirk persists (Edge session-restore) — cosmetic, kiosk mode will remove it.

**2026-11-28 (eve) — BOOT-INTO-SERVICE (autostart) PROVEN on the tablet.** `appliance/boot/install_autostart.ps1` (+ Install/Remove `.bat`) registers two logon scheduled tasks: **"P25 Appliance - AP"** (elevated, hidden, runs `stand_up_ap.ps1 -NoPause`) and **"P25 Appliance - Receiver"** (normal user, +15 s so the AP is up first), both `-AllowStartIfOnBatteries -DontStopIfGoingOnBatteries` (the tablet runs on battery) with no run-time limit; it file-picks the receiver `.bat` at install. Added `-NoPause` to `stand_up_ap.ps1` so the boot task doesn't hang on its `Read-Host`. **PROVEN 2026-11-28:** after reboot + manual login, the hotspot came up and the receiver launched hands-off, phone auto-connected. **Remaining for full hands-off:** auto-login (pairs with the local-account item) so login itself needs no password. **Minor quirk:** the browser opens a 2nd tab — our launcher opens the map once; the duplicate is Edge "continue where you left off" restoring the prior tab (an Edge setting, or killed for good by the planned kiosk mode). NOT an engine bug; do not touch the sealed engine for it.

**2026-11-28 (eve) — Wi-Fi feature group (A) essentially DONE + PROVEN on the tablet.** Built `appliance/wifi/stand_up_ap.ps1` (+ UNC-safe `.bat`) — one field-ready script that: (STEP 1) disables hotspot auto-off via `icssvc` registry `PeerlessTimeoutEnabled=0`; (STEP 2) sets a recognizable SSID/password via `ConfigureAccessPointAsync` (default `P25-MAP` / `lookout2026`, editable at the top); (STEP 3) starts the hotspot (WinRT, proven); (STEP 4) opens the firewall for `:8080`/`:8081`. Logs each step so a failure names itself. **PROVEN 2026-11-28:** ran clean through all 4 steps, phone joined `P25-MAP`, the live map loaded over the hotspot. Roadmap chips for auto-off / firewall / SSID flipped to done. **Two PowerShell landmines cost a run each (now in the lint):** (1) a Unicode em-dash in a string breaks parsing under the ANSI reader — keep `.ps1` **ASCII-only**; (2) `$port:` in a double-quoted string parses `:` as a drive qualifier — use `${port}`. A static lint (`grep -P` for non-ASCII + `$var:` + backtick-space + brace balance) is the pre-delivery check, since there's no PowerShell in the sandbox to parse-check.
  - *Field note:* the phone reached the map at the tablet's **LAN** IP (`192.168.2.170:8080`) via ICS NAT, not `192.168.137.1`. Works here because the tablet had Ethernet; with no uplink in the field it'll be `192.168.137.1`. The receiver's phone-IP reporting is worth a look when we do the no-uplink/loopback piece.
  - *Still open in group A:* loopback-adapter for no-uplink start; captive-portal auto-open (stretch).

**ENGINE BACKLOG (not appliance — fix in the sibling `PC-P25-Receiver-and-GPS-Map-Plotter`, then re-sync `receiver/`):** CURRENT SPEAKER display can **miss the very first call** on a viewer — the speaker is held only `SPEAKER_HOLD_S=8.0` s server-side (`units_kml.py`) and surfaced via the units poll (`d.speaker` in `map.html`); a browser whose first poll lands after the keyup clears shows nothing for that one call, then works on every call after. Intermittent, self-corrects; low priority. (It is NOT Listen-dependent — the display reads the poll, not the audio WS; Jim confirmed it shows with Listen off after the first call.) Possible fix: longer hold, or an immediate push on keyup.

**2026-11-28 — REPO ESTABLISHED. Foundation laid: sealed v2.6 receiver + the proven Wi-Fi bring-up + docs.** Jim created this repo ("filler up") to hold the appliance line as its own public repo (he chose a separate repo over a folder/branch in the sibling). Laid down: `receiver/` (verbatim v2.6), `appliance/wifi/bringup_wifi.ps1` (today's proven WinRT hotspot bring-up), the two appliance PDFs in `docs/`, this CLAUDE.md, README. **Proven already on the tablet today (in the sibling's session):** the WinRT autoscript starts the hotspot from Off → Success/On hands-off; a phone joined (`192.168.137.140`, gw `.137.1`); the full receiver ran live on the stripped tablet (RUGLINE RT-I10Y, N5100) serving the map to the phone over the hotspot, no router. So the appliance concept is validated end-to-end; this repo is where it gets hardened into a boot-into-service box.

**v3.0 FEATURE SET — what the appliance adds over the 2.6 lite install (the build backlog):**
- **Serves its own Wi-Fi (no router):** auto-bring-up hotspot on start (✅ PROVEN — `appliance/wifi/`); hotspot **auto-off disabled** (TODO); recognizable SSID + crew-typable password (TODO); firewall open for `:8080` on the hotspot Public profile (TODO); loopback-adapter so it starts with **no uplink** (TODO); **captive-portal auto-open** — phone pops the map & stays connected (TODO, 3.x stretch).
- **Boots into service (hands-off):** autostart hotspot + receiver on boot + auto-login (TODO); auto-respawn on process death (TODO).
- **Self-healing (the folded-in 2.7):** **audio-flow watchdog** — recover from a silent stall (sleep/USB-suspend/RF) (TODO, Edit A — hold exact shape until the overnight failure is reproduced in the sibling); **keep-awake assertion** (`SetThreadExecutionState`, never idle-sleep) (TODO, Edit B); heartbeat + forensics (TODO).
- **OS/power hardened:** never sleep/blank, no hibernate, USB selective suspend off, Fast Startup off (TODO — `powercfg` recipe in `docs/Running It as an Appliance.pdf`); Windows Update **= the airgap is the freeze** (DECIDED 2026-11-28, no script — a field box has no uplink so no update channel exists; the software freeze was REJECTED: no-auto-reboot GPO/registry is unreliable on Win11 25H2 per MS's own docs + field reports, and disabling WU services is invasive + Windows fights it. Update is deliberate/local: connect → fully patch → one reboot to clear "Pending restart" → confirm clean → disconnect = time capsule. Documented build-step procedure, not a shipped script. Do NOT re-propose the services-disable.); survives power-pull → cold-boots to working (acceptance test); **local admin account** (no Microsoft-account/PIN — today's SMB+UAC gremlin designed out).
- **Stripped posture:** single-purpose box, nothing else installed, radios off (deployment choice, documented); optional kiosk — boot full-screen into the map, desktop locked (TODO).
- **Field hardware:** single-USB mobile wiring (UFO202 + Garmin + 12V industrial hub → one cable); RF/ground hardening (Jim's domain, documented).
- **Ships with:** the two `docs/` PDFs (✅ in place).

**Next:** Jim's call which feature to build first. Leading candidate = finish the Wi-Fi layer into one self-standing "bring up the box's AP" script (auto-off disabled + firewall + SSID/password), since the bring-up is already proven. Then autostart-on-boot. Keep-awake (Edit B) is a one-shot win and low-risk. The audio-flow watchdog (Edit A) waits on reproducing the overnight silent-decode failure (see sibling CLAUDE.md).

---

## Landmines

- **Never edit the decode engine to add appliance behavior.** Engine = sealed `receiver/System Files/*.py`, synced from the sibling. Appliance behavior goes in `appliance/` + OS config.
- **UNC path trap (bit us 3× on 11-28):** a `.bat` run from `\\server\share` fails (`cd /d` → "CMD does not support UNC paths" → defaults to C:\Windows → relative lookups miss). Copy to a LOCAL folder first, or make the `.bat` UNC-safe with `pushd`/`popd`.
- **Windows Mobile Hotspot = ICS underneath** → the box IS the DHCP server + gateway at a **fixed `192.168.137.1`**; clients get `192.168.137.x`; map at `http://192.168.137.1:8080`. The receiver's Phone/QR works if it reports `.137.1` as the box IP.
- **Mobile Hotspot GUI greys out with no internet** → unlock via a loopback-adapter profile + the WinRT tethering API (the PS1 already uses WinRT, so it starts even when the GUI toggle is dead — that's why it's the chosen path).
- **Phone drops a no-internet Wi-Fi for cellular** → "Stay connected / Always" + Auto-connect (the exact Lookout/Traveler landmine). The real fix is the captive-portal auto-open layer.
- **Tk GUI / Windows-only scripts can't be tested in this sandbox.** Logic-verify only; Jim's run on the tablet is the test. Give files to his Downloads (bridge) or `C:\Shared` (the PC↔tablet LAN share).
- **Keep it public-safe** — zero employer/agency reference; Jim's name is fine.

---

## Resume procedure

1. Clone; attach with push access (`add_repo`, `access: push`). Shallow clone — push with `git -c push.negotiate=true push`.
2. Read this → `appliance/README.md` → the live code. For engine/DSP depth read the sibling **`PC-P25-Receiver-and-GPS-Map-Plotter`** CLAUDE.md, and **`P25-GPS-Decode`** for the decode internals.
3. Appliance work lives in `appliance/` + OS config; the engine is sealed in `receiver/`. Test logic in the sandbox; hand hardware/Windows checks to Jim.
4. Version bumps per EDIT SESSION, not per edit; hold full packaging until a build is confirmed working on the tablet.

*Keep this file current and lean.*
