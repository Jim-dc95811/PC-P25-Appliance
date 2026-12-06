# Diagram reality-check — edit log (2026-12-05, before batch correction)

Checked every text entry in L1/L2/L3 against the **master diagram** + the **verified code**.
"Is this reality for THIS product?" — not "is it in the inherited code." Failures found:

## REALITY ERRORS (must fix)

**R1 — ArcGIS Earth is NOT part of this product.** It's a *Lookout-lineage vestige* in
`units_kml.py`'s code (the old `build_kml` / `/open.kml` NetworkLink). The appliance's map
is a plain web page — the box's own WebView2 full-screen display (P25Display) + the crew's
phone/tablet browsers. ArcGIS Earth is nowhere in the master diagram. Remove:
- **L2** map-server box: delete `AND as KML (ArcGIS Earth)` → "a web map any browser opens."
- **L3** map-server bullet: delete the `build_kml → NetworkLink units.kml for ArcGIS Earth …` line.
- Also correct **CLAUDE.md trail §G** — drop the "two faces / ArcGIS Earth" framing (overstated).

**R2 — (L3) crew-screen phone misplaced INSIDE dispatch.** The crew screen (showing the
Teams QR) is on the CREW side, read by the box camera — not held by the dispatcher. Move it
out of the dispatch group: dispatch = Google Maps → QR Broadcaster → Teams (dispatcher
screen-shares, over the internet); the crew's screen sits between the air gap and the camera.

**R3 — (L3) the "QR, as light" arrow lands in empty space, not the camera.** Reroute to the
real topology: Teams (dispatch, online) →[internet screen-share]→ crew screen (crew, online)
→[AIR GAP · QR as light]→ box **CAMERA** (the only crossing). Camera is the entry point.

**R4 — unverified marker colors stated as fact** (I read `map.html` only at the contract
level — never confirmed the real colors):
- **L2** map-server box: `green = fleet · blue = you` — inverted vs the diagram's OWN legend
  (blue = map & positions, green = your own GPS) AND unverified. Remove the color line.
- **L3** map-server bullet: `green fleet · blue LOOKOUT` — same; remove/soften.
- FIX REQUIRES: read `map.html` in full to get the real marker colors before re-asserting any.

**R5 — be precise: C4FM vs the 48 kHz PCM sample rate (L2 + L3).** C4FM is the P25 Phase-1
modulation — 4-level FSK, **4800 symbols/s** (9600 b/s). It is NOT 48 kHz. 48 kHz is the PCM
**sample rate**. (Jim, 2026-12-05.)
- **USB sound-card box:** it digitizes the radio's **detector audio** — the analog C4FM
  baseband (voice + GPS, one feed). DROP the bare "48 kHz" here (it welds C4FM to 48 kHz).
- **SPLITTER output (on :7355):** label it **"C4FM at 48 kHz PCM"** (s16le, mono) — per Jim,
  that is the correct place for the 48 kHz PCM. It's what the splitter fans to the readers.

## CONSISTENCY / OMISSIONS (Jim's call)

- **C1 — (L1)** the "QR as light" arrow goes dispatch→box directly, skipping the crew screen
  (the light actually crosses crew-screen→camera). OK as a simplification, or show the step?
- **C2 — (L2)** the box's OWN full-screen display (P25Display / WebView2) isn't shown — only
  phones via the router. Add "the box's own screen" as a viewer? (L3 does show it.)
- **C3 — (L3)** word "sealed" (B header) vs the credo's "nothing is sealed." Reword to
  "proven, bolted-in engine"?

## COSMETIC

- **X1 — (L3)** "detector audio" arrow label truncates to "detector au…" — shorten/reposition.
- **X2 —** voice vs destination lines both read gold-ish — make the legend colors distinct.

---
*Status: CORRECTED 2026-12-05 (Jim: "get those edits in now"). R1–R5 applied to L2 + L3; L1
left as-is (makes no marker-color claims; its air gap is an honest simplification = C1 kept).
C2 added (L2 box's-own-display note). C3 reworded ("proven kernel bolted in", not "sealed").
Marker colors verified against `map.html` L129: GREEN #2ecc71 live fleet · AMBER #f1c40f stale
· SELF #17c3b2 teal = MY POSITION. Corrected PDFs delivered to Jim's Downloads ("… (corrected)").
Still open: the `setup_guide.html` opener (wrong cell-phone dispatch) rides with the setup-guide
rebuild, not this batch.*

---
*Round 2 (2026-12-05, Jim live) — visual pass on all three:*
- *Real scannable QR codes (project's own `qr_svg.py` encoder; payload `30.39710,-81.93920` → the
  reader turns it into a pin): L3 at QR Broadcaster + Teams + crew phone (the one QR flowing through);
  L2 beside the camera; L1 in the dispatch box.*
- *Renamed SPLITTER → "Virtual PCM Splitter" (L2 + L3).*
- *QR-reader output relabeled "a pin drop" (L2 + L3).*
- *Arrow out of the crew phone labeled "to camera ↓" (L3).*
- *Small Starlink dish beside the router, WAN side (L2 + L3).*
- *Router→devices link relabeled "Ethernet / Wi-Fi" (L2 + L3).*
- *Overlap/readability fix: no arrow crosses any label now — air-gap rerouted below the dispatch
  strip into the camera, the self-GPS "fix" label lifted clear of the green arrow, the truncated
  "detector audio" label dropped; L3 moved to a larger (17×11) sheet + bumped the tiniest fonts so
  the dense diagram is legible. All three render on ONE page; verified by screenshot.*
- *Delivered to Downloads as "… (corrected 2).pdf".*
