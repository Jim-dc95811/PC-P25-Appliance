# Dispatch QR Broadcaster

The **dispatch-side** tool for the appliance's offline directions feature. One dispatcher
turns a destination into a QR code and shares that one browser window in Teams; every unit
in the meeting points its tablet camera at the code, and the destination lands on that
unit's own offline map, which then routes to it. One coordinate, one QR, every unit routed.

## What's here

- **`Dispatch QR Broadcaster v5.html`** — the tool. A single self-contained file: double-click
  it and it opens in Edge. No Python, no server, no internet, no install. The QR is drawn by
  the page itself (the proven byte-mode encoder, ported to JavaScript), so a locked-down PC
  runs it fine and it won't trip Defender like a zip or exe.
- **`Dispatch QR Broadcaster User Guide.pdf`** — the user manual, with the system diagram.

## How dispatch uses it

1. Open the file in Edge; **Share** that tab in Teams, once.
2. In **Google Maps**, right-click the destination → click the coordinate to copy it.
3. In the Broadcaster, press **Ctrl+V** (or click **Paste coordinate**). The QR redraws.
4. Each unit scans the on-screen QR with its appliance camera; the box builds the route.

The destination crosses from the online dispatch PC to the offline boxes **as a picture** — a
QR the camera reads — so the two never share a network and nothing leaves the dispatch PC.

The capture + routing side lives on the appliance (see the repo root). This folder is just the
dispatch end. Source for the manual and diagram is in [`../docs_src/`](../docs_src/).
