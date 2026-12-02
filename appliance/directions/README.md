# Directions Capture — the appliance's camera side

The **unit-side** half of the offline directions feature. The tablet's camera reads a QR a
dispatcher shares in Teams (made with the [Dispatch QR Broadcaster](../../dispatch/)), decodes
the destination, and drops it on **this box's own offline map** as a gold destination pin. The
route to it draws later, once the on-box routing engine lands — this is the capture + display
of the destination.

## Why it's built this way

The idea came from Jim's **GMDS QR Receiver** (a proven camera-side tool). Its *decode engine*
is excellent — a bright-screen decode ladder (gray → gamma-darken → CLAHE → Otsu) plus tolerant
coordinate/JSON parsing — but its *output* wrote a Google Earth Pro KML pin, which is the wrong
target for the appliance. So this is a clean rebuild: the proven decode engine is kept as a
**sealed module** (`qr_decode.py`, bit-faithful, owned here), and the output is replaced by a
small **isolated feed** the appliance map reads.

- **One coherent program** — camera + decode + a tiny HTTP feed, nothing else. No KML, no
  Google Earth, no network calls out, no Windows control.
- **Isolated by design** — the feed runs in its own thread and holds only the current
  destination. If the camera stalls, the feed keeps serving the last destination; if the feed
  can't bind its port, the camera window still runs. Neither can take the other down, and
  **nothing here touches the receiver, its GPS feed, or its map server.**

## What's in here

- **`Directions Capture.bat`** — the one file to run.
- **`System Files/qr_decode.py`** — the sealed decode kernel (GMDS-derived, owned here).
- **`System Files/directions_capture.py`** — the app: camera + decode + the destination feed.
- **`System Files/directions_capture.ini`** — camera / exposure / port settings.
- **`System Files/INSTALL_REQUIRED_PYTHON_PACKAGES.bat`** — installs `opencv-python pillow numpy` once.

## How it connects to the map

The app serves the current destination at **`GET http://<this box>:8090/destination.json`**
(CORS-open, so phones on the hotspot read it too). The receiver's `map.html` polls that feed
every 2 seconds and shows one gold destination pin — appearing when a QR is scanned, clearing
when the destination is cleared. **`units_kml.py` (the GPS/units path) is untouched**; the only
change on the receiver side is an additive destination layer in `map.html`.

The destination feed uses **port 8090**. For a phone on the hotspot to see the pin, the
appliance firewall must allow inbound TCP 8090 the same way it allows 8080 (the map).

## Flow

1. A dispatcher shares one QR in Teams (the Dispatch QR Broadcaster).
2. This box's camera reads it → **Directions Capture** decodes the coordinate.
3. The destination appears on this box's map (and any phone viewing it) as a gold pin.
4. (Later) the box draws the route to it — the capture side already carries everything needed.
