# PC-P25-Appliance

**The hardened, dedicated-appliance build of the PC P25 Receiver & GPS Map Plotter.**

The receiver reads P25 Tier-1 GPS straight off the air (an analog radio's detector audio → a USB sound card → software) and plots every unit on an offline map by its ID, with your own position from a USB GPS — served to any phone in a browser. The fleet's **voice** plays on the box itself through a companion decoder (dsd-fme) off the same audio feed. No cloud, no internet.

This repo is the **appliance** version of that receiver: the same proven receiver, wrapped so a dedicated box **boots straight into service**. Power it on, scan a QR, and a phone gets the live map — no sign-in, no clicks, no internet.

> **Two builds, one engine.** The **[lite install](https://github.com/Jim-dc95811/PC-P25-Receiver-and-GPS-Map-Plotter)** is software you launch and operate on any PC. **This** is the box that boots into service. The decode engine is identical and shared — this repo only adds the appliance layer around it.

## Download

The ready-to-run package lives on Google Drive (the no-Defender-flag download):

**⬇ [Download the receiver (Google Drive)](https://drive.google.com/drive/folders/1fVdPJrd___i4aROW7w6KSEqq2H7xG2Ni)** — one folder; extract, then double-click `Start Claude McNally P25 Receiver.bat`.

Setting it up with an AI assistant? The **Build It With Your AI** guide is in that same Drive folder — hand it to your assistant and it walks you through the whole build, one step at a time.

This repo is the source / project page; the Drive folder is the download. The **appliance build is this receiver package plus the `appliance/` layer in this repo** (boot, autostart, hardening, self-healing) — a dedicated box is provisioned from that combination, not from a separate appliance download.

## What the appliance adds

- **Serves the live map to every phone** — plug the box into a small travel router by Ethernet; the box takes a static address (`192.168.137.1`) with a dead-end gateway and its Wi-Fi off, so it serves the map to any phone on the router's Wi-Fi while staying fully offline. (A self-hosted hotspot mode is retained as a fallback.)
- **Boots into service** — the receiver and the full-screen map come up on power-on, hands-off.
- **Self-healing** — never idle-sleeps while running; recovers from a stalled audio stream; relaunches if it ever dies.
- **Hardened for unattended use** — no sleep, no hibernate, no surprise reboots; survives a power-pull and cold-boots back to working.

## Layout

- **`receiver/`** — the receiver package (decode + map + voice + directions), the same receiver the lite install ships. Edited here directly and kept in sync deliberately — nothing is sealed or auto-synced.
- **`appliance/`** — the appliance layer: Wi-Fi bring-up, autostart, hardening, self-healing. See `appliance/README.md`.
- **`dispatch/`** — the **Dispatch QR Broadcaster**: a single self-contained HTML file that lets a dispatcher send one destination to every unit's offline map through a Teams screen-share. Includes its user guide. See `dispatch/README.md`.
- **`docs/`** — *Running It as an Appliance* (the hardening doctrine) and a *Software & Security Assessment* for an IT/security review.

## Maps

The receiver reads offline maps you make with the free [ArcGIS Earth Unlocked](https://github.com/Jim-dc95811/ArcGIS-Earth-Unlocked) tools (`.tpkx` / `.mbtiles`). Drop them in `receiver/Maps/`.

## Status

Proven. The appliance boots hands-off end to end — power-on → autostart → full-screen map, served to any phone — and survives a power-pull; proven on the box through **v4.0** — router-owned LAN, self-healing splitter, voice via dsd-fme, and offline turn-by-turn directions dispatched by QR (v3.28), plus the v4.0 field-UX pass. See `CLAUDE.md` for the current state.

---

*Receive-only. This software only ever listens; it never transmits or alters a radio.*
