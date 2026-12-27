# Appliance layer

> **Current deployment: PC P25 Appliance v4.1.** The instructions below describe the earlier appliance-development layer and are retained as engineering history. For a new deployment, use the [v4.1 Drive folder](https://drive.google.com/drive/folders/1i77tGVvjxLpBbRU92MZ_0RHUhX1iBtuT), the [v4.1 Install Guide](https://drive.google.com/file/d/10WmItoXAJpId-uwmgHkWciDf4jDahdn0/view), and the [v4.1 dependency manifest](https://drive.google.com/file/d/1J0KgKHc839-raoLiqnP1cw3mzN2vAAVE/view). The [build record](https://drive.google.com/file/d/1elu6NCTQ0hYClYY1wT_zFpssd-v-g6ih/view) documents the latest field-tested configuration. Do not treat earlier hotspot or OS-hardening notes as the current setup instructions.

Everything in this folder wraps the receiver in `../receiver/` to turn a dedicated Windows box into a hands-off appliance. No file here touches the decode engine — this layer is Wi-Fi, boot, OS hardening, and self-healing around it. (That's organization, not a privilege wall: every file in this repo, `receiver/` included, is editable here — see CLAUDE.md. "Sealed" is retired wording.)

> **⚠ RE-GROUNDING (2026-12-05) — read before the build-order below.** Two things postdate this doc:
> - **Network: a travel router owns the LAN now (v3.27, proven).** The box's own hotspot was retired (the "P25 Appliance - AP" logon task is dropped). So the "box hosts its own hotspot / DHCP at `192.168.137.1`" lines below, and the loopback-adapter one-time step, describe the **pre-v3.27 self-hotspot model** — kept as the record, no longer the field path. (The `wifi/` code is retained as a fallback.) See CLAUDE.md's v3.27 section + the master diagram.
> - **Status: the build-order below is largely DONE/PROVEN** (autostart, OS hardening, self-healing, kiosk) — it reads as a to-do list, but the appliance boots hands-off end to end through v3.27. The live state is CLAUDE.md's Current-state.

The guiding principle (full doctrine in `../docs/Running It as an Appliance.pdf`): **shrink the state space.** A shared PC has endless wildcards — other apps grabbing the sound card, power events, updates. A dedicated box removes them so the one job always runs.

## One-time per box (manual — do these once)

These are deliberately **not** scripted, each a one-time setup step like a firmware update; `Set up this box.bat` handles everything else automatically.

1. **Install the Microsoft KM-TEST Loopback Adapter.** Device Manager → Action → *Add legacy hardware* → Next → *Install the hardware that I manually select* → **Network adapters** → **Microsoft** → **Microsoft KM-TEST Loopback Adapter** → Finish. This is what lets the hotspot start with **no internet at all** — Windows tethering needs *a* connection profile to host from, and the loopback adapter always provides one. `stand_up_ap.ps1` finds it by driver description, so its name doesn't matter.
2. **Set auto-login** so power-on reaches the desktop by itself: Settings → Accounts → Sign-in options → turn OFF "require Windows Hello sign-in for Microsoft accounts", then run `netplwiz` → uncheck "Users must enter a user name and password". `provision.ps1` warns loudly if this is missing. (The durable version — a dedicated local admin account — is T1-A.)
3. **Disable any built-in GPS sensor** (e.g. a u-blox "GPS/GNSS Location Sensor") in Device Manager — otherwise it hijacks the receiver's serial-GPS auto-probe and the real Garmin never gets read, so MY POSITION goes blank. (See the CLAUDE.md landmine.)
4. **Stage `P25Display.exe`** (built once with `display/Build P25Display.bat` on a PC with the .NET 8 SDK) into the setup folder's `System Files\` before running `Set up this box.bat` — the setup refuses to run without it.

## Build order

1. **Wi-Fi** (`wifi/`) — the box hosts its own hotspot so a phone can join with no router.
   - `bringup_wifi.ps1` — **PROVEN**: starts the hotspot via the WinRT tethering API (works even when the Mobile Hotspot GUI toggle is greyed out for lack of internet). Prints the SSID/password/gateway.
   - *TODO:* disable hotspot auto-off (hold unattended), open the firewall for `:8080` on the hotspot profile, set a recognizable SSID + crew-typable password, loopback-adapter so it starts with no uplink at all.
   - *Stretch:* captive-portal auto-open so the phone pops the map and stays connected.
2. **Autostart** — hotspot + receiver come up on boot, auto-login, zero clicks; auto-respawn if a process dies.
3. **OS hardening** — never sleep/blank, no hibernate, USB selective suspend off, Fast Startup off; freeze Windows Update; local admin account (no Microsoft-account/PIN dependency). `powercfg` recipe in the doctrine PDF.
4. **Self-healing** — keep-awake assertion (`SetThreadExecutionState`, never idle-sleep); audio-flow watchdog (recover from a silent capture stall); heartbeat + forensics.
5. **Kiosk** (optional) — boot full-screen into the map, desktop locked.

## Notes

- **Fixed addressing:** Windows Mobile Hotspot is ICS underneath — the box is the DHCP server + gateway at **`192.168.137.1`**, clients get `192.168.137.x`, the map serves at `http://192.168.137.1:8080`.
- **UNC trap:** never run these `.bat`s from a `\\server\share` path — copy to a local folder first (or the script uses `pushd`/`popd`).
