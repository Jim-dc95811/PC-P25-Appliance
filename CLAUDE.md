# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** This file is the durable orientation: the resume
protocol, the architecture rule, the current state, and the landmines. The dated
build history is in **`JOURNAL.md`** (reference, not required reading). **Public
repo — keep this file public-safe** (no employer/agency names; Jim's own name is
fine).

---

## 🚨 FRESH CLAUDE? STOP — 60 SECONDS BEFORE YOU TOUCH ANYTHING.

You just arrived from a **compaction summary. It made you feel oriented. You are not.** A summary over-weights whatever the last session was doing and *will* hand you the architecture backwards — this has broken this project for real. Jim's #1 pain is a resuming Claude who acts bold on half a memory. **Slow is correct. Four moves, in order:**

1. **Open the picture** → `docs/images/master_system_diagram.png` (30 sec, the whole machine on one page). The summary did not give you this.
2. **Trust the live state, not the summary** → the ruling file `C:\Current Master Folder\Version Revision Notes.txt` + the **Current state** section below. The live repo and the ruling file WIN over any summary, every time.
3. **Before you WRITE one byte to Jim's PC → pass the DELIVERY GATE** (below): say the current version and the exact `C:\Current Master Folder\...` path. If your `device_commit_files` devicePath does not start with `C:\Current Master Folder\`, you are repeating the 2026-12-04 sabotage — STOP.
4. **Delete these four wrong priors a summary plants** (they bite once per compaction):
   - **Voice is OUT of the receiver** — dsd-fme does voice off `:7355`. Do not "restore" it into the receiver.
   - **P25 is half-duplex** — ONE radio keys at a time; there is no simultaneous voice+GPS; the speaker's own fix comes from the voice Link-Control source ID.
   - **Nothing current is "sealed."** The ONLY frozen thing is an Archived folder. Every file in the current version folder is yours to perfect.
   - **The orchestrator `appliance_display.pyw` is the real boot path**, not the Start bat.

Everything below this banner is the depth behind these four. Read the section your task touches **in full** before you edit it. The mission (the credo below): **make the diagram real, and perfect each function in the fewest clean lines.**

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
              ├─→ dsd-fme  (reads :7355) → VOICE, played out loud ON the box (heard here, NOT streamed)
              └─→ DECODER  (reads :7355) → fleet POSITIONS                 ("the brain")
   GPS puck             → MY POSITION (your own fix, NMEA)                 ┐
   Camera →(QR)→ QR reader → POSTs the destination                        ├─→ MAP SERVER (:8080)  → PIN + ROUTE + turns
   Offline maps (.tpkx)                      → map tiles                  ┘        │
                                                                                   │
        Ethernet → [cable] → Router (owns the LAN · DHCP · reserves the box .8.2 by MAC) → Wi-Fi → Phone · Tablet · Laptop
                              Router WAN ← optional Starlink (units get internet; the box stays offline)
                                            (each device: live map + pin)
───────────────────────────────────────────────────────────────────────────────────────────────────
PORTS    :7355 splitter PCM (dsd-fme + decoder read it) · :8080 map · :10110 NMEA/GPS feed
OFFLINE  the only thing that ever enters is a QR, as light. No internet, no cell, no cloud.
NETWORK  the BOX is a DHCP client; the Router owns the LAN (gateway 192.168.8.1) and reserves the box 192.168.8.2 by MAC.
         Router WAN = optional Starlink (connected units get internet; the box itself stays offline). One subnet, one QR.
VOICE    plays on the box via dsd-fme, heard right there — NOT streamed to the devices, and NOT in the receiver
         (since v3.24; don't "restore" it in the receiver). The devices get the map + pin only.
P25      one half-duplex channel: ONE radio keys at a time. GPS rides the quiet between calls; the speaker's
         own fix comes from the voice frame's Link Control source ID. There is no simultaneous voice+GPS.
```

**One-line reading:** the radio audio is split once on `:7355` — **dsd-fme** speaks the fleet aloud on the box, the **decoder** turns it into map positions; your **GPS** and a QR'd **destination** join them on the **map server** (`:8080`), which routes to the destination and draws the line + turns, served out the **Ethernet** to a **router that owns the LAN** (it reserves the box `192.168.8.2` by MAC; WAN is an optional Starlink for the units, the box itself stays offline) and over **Wi-Fi** to every screen — all while the box stays offline.

---

## 🎯 THE MISSION CREDO  ·  Jim, 2026-12-05

- **The only thing that's preserved is an Archived folder.** Once a version is frozen into `Archive\`, it's a time capsule — never touched. That's the whole protection rule.
- **The current version folder has zero protected files.** Every line in it is fair game. There is no "sealed kernel," no "don't touch this script" — that was a misread of the anti-patchwork preference, which is about *how* code gets built (clean and coherent, not byte-copied Frankenstein plumbing), not *which files* can change.
- **The mission:** bring the master system diagram to life — every box, every arrow, made real — and perfect each function with the **fewest lines that do the job cleanly.**

---

## 📁 FIRST, ALWAYS — the sanctified master folder + the version rule

**This is the primary rule of the project. It outranks everything below it.**

### ⛔ THE DELIVERY GATE — pass this BEFORE you write ANYTHING to Jim's PC  ·  added 2026-12-04 after a real sabotage

A resuming Claude read the compaction summary, *felt* oriented, skipped actually reading this file and the ruling file, and "fixed" the project by scattering loose files into `C:\Shared\...` + GitHub — never touching the real master v3.27 folder. Jim deploys from the master folder, so for an hour NONE of the fixes reached him and the bug persisted. **A summary is not a source of truth; it will make you feel ready when you are not.** So the FIRST time you are about to `device_commit_files` ANYTHING to Jim's PC this session, you must ALREADY have done, in THIS session:

1. Staged + READ `C:\Current Master Folder\Version Revision Notes.txt` (the ruling file).
2. Told Jim, in one line, the CURRENT VERSION and the exact `C:\Current Master Folder\...` destination path you're about to write.

**THE INVARIANT (the tripwire — if you remember one thing, this one):** every file change lands ONLY inside `C:\Current Master Folder\<current version folder>`. `C:\Shared` is NEVER a write target for a change — it only ever receives a COMPLETE version folder that JIM copies. GitHub is RAM. **If your next `device_commit_files` devicePath does not start with `C:\Current Master Folder\`, STOP — you are repeating the sabotage.** Say it before the first write: "Writing to <full path> — under C:\Current Master Folder? YES." If the honest answer is NO, do not call the tool.

**Build each changed file FROM the master folder's staged bytes** (stage it → apply your delta → commit back), NEVER from the GitHub repo — the repo can be stale (2026-12-04: repo said `VERSION 3.26`, master said `3.27`; committing the repo copy would have silently reverted it).

- **The sanctified folder is `C:\Current Master Folder`** on Jim's PC (reached via the bridge). The live, authoritative copy of the project lives there. **GitHub is RAM** — scratch space for testing only. The folder wins over GitHub, always.
- **The single ruling file is `C:\Current Master Folder\Version Revision Notes.txt`.** Read it first. It carries the standing rule and the full version history for the whole project.
- **The deliverable-doc ledger is `C:\Current Master Folder\Document List.txt`** (mirrored to `docs/DOCUMENT_LIST.md`). It tracks every PDF/guide/diagram: what it is, where it lives, its version, and — the column that matters — where its editable SOURCE is. Jim's standing rule (2026-12-05): "keep a document list and track these, don't create them and forget them." So when you create a doc, add a row the same session; when you update one, bump its "Last updated" there; never leave an orphan. A doc with SOURCE `[none]` has no editable source and must be rebuilt from its PDF — recreate a committed source the next time you touch it and flip the flag.
- **The current version lives ONLY in the master-folder root; Archive holds ONLY superseded versions; the same version name is NEVER in both at once.** (Current = the newest `vX.Y` in the root; every superseded version is moved to Archive.)
- **The standing rule, no exceptions:** nothing on any file changes in any way without —
  1. **FREEZE** — copy the current (soon-to-be-old) version folder intact into `C:\Current Master Folder\Archive\` (one frozen copy per version, never overwritten).
  2. **BUMP** — rename the root folder to the new version **and** update every in-app version string together (`traveler_pc.py` `VERSION`, `traveler_launch.pyw` window title, `map.html` `<title>` and the on-screen bar). After this the old version is only in Archive and the new one only in the root.
  3. **NOTE** — add a dated entry to Version Revision Notes saying exactly what changed.
  4. **EDIT** — only now make the change.
- **Division of labor** (Claude works over the bridge — it can *write* files and whole folders to the PC and into Archive, but **cannot move, rename, or delete** there): **Claude** builds the new `vX.Y` folder in the root (old files + the changed file + all version strings bumped) and updates Version Revision Notes — the change lands *only* in the new folder, never edited in place; **Jim** moves the old version folder into `Archive\` when done (an intact Explorer move, no duplicate, no collision).
- **Every version folder carries an `Appliance Autostart` subfolder** (`Install autostart.bat` + `install_autostart.ps1` + `stand_up_ap.ps1` + `appliance_display.pyw`) so the box can be re-pointed to that version without hunting for the installer. Carry it into every new `vX.Y`.
- The visible/running version is the tell for which build is live; it must **always equal the folder name**. This rule exists because the box kept saying one version on the outside and another the moment it ran.

Current live version: **v3.28** — `C:\Current Master Folder\Claude McNally P25 Receiver v3.28` — **PROVEN ON THE BOX 2026-12-05**: the OFFLINE-DIRECTIONS fold-in, and with it **the full PC P25 Dispatch System, tested end to end and working** (Jim: "completed and successfully tested the PC P25 Dispatch System in its entirety"). The dispatcher QRs a destination → the box's camera reads it → the box routes to it on the crew's offline imagery and draws the line + turn-by-turn — all offline. **v3.27 → Archive now** (Jim's move; it was hotspot-undo + the dsd-socket fix + the hardening pass, proven earlier 2026-12-05). **Remaining publish step (not yet done):** advance the public download pointer (Drive / README) to the v3.28 package.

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

## ⛔ ONE STANDALONE PROJECT — the edit discipline

Everything you need before touching anything is in the 🚨 banner + the cliff-notes + the credo + the delivery gate above; this section adds only what they don't.

- **This is ONE standalone project (Jim, 2026-11-29): no shared engine, no sealed code, no other repo.** Every file here is this project's own — edit any of it directly. (A stale `.githooks` pre-commit guard may block a `receiver/` commit — obsolete; `ALLOW_RECEIVER_SYNC=1` or delete `.githooks`.)
- **Folders = organization, not a privilege boundary:** `receiver/` = decode + map code; `appliance/` + OS config = boot / hotspot / hardening. Change whichever the task needs.
- **Understand → confirm → edit, one step at a time.** Read the file you're touching in full, then reply to Jim with (a) which layer, (b) what reads/writes it, (c) the one thing that breaks if you're wrong — and wait for his go. Don't edit then explain.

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

## Repo layout  *(mirrors the deploy package; binaries like P25Display.exe / imbe_ota.exe / the dsd-fme tree are gitignored)*

```
receiver/            the package (decode + map + voice + directions)
  Start Claude McNally P25 Receiver.bat     manual-run path (NOT the boot path — see the install landmine)
  System Files/      LIVE: traveler_pc.py (GPS decoder — reads the splitter :7355, serves NMEA :10110),
                     units_kml.py (map :8080 + the directions endpoints), map.html + leaflet,
                     garmin_usb.py / nmea_gps.py (self GPS), combo_core.py (GPS gate; voice branch
                     removed at v3.24), live_core/framer/frontend/fsk4_demod/fsk4_taps/pdu_blocks/
                     bch_nid (decode), qr_svg.py + phone_qr.png (Phone-button QR), pick_maps.py,
                     traveler_launch.pyw, route_engine.py (v3.28 Valhalla routing).
                     DEAD since v3.24 (unreferenced, safe to delete): imbe_decode.py, imbe_tables.py,
                     voice_frames.py, voice_ws.py.
  P25 Voice Receiver/   WHERE VOICE LIVES NOW: splitter.py (owns the card, serves :7355) + dsd-fme-portable.
  QR Directions/        the GMDS QR reader (v1.1) — decodes a dispatch QR, POSTs the destination to :8080.
  Maps/                 drop .tpkx / .mbtiles here
  Troubleshooting/      Check my setup.bat -> self_check.py
  voice_build/          mbelib C sources for imbe_ota.exe — DEAD (the receiver no longer vocodes; dsd-fme does)
  *.pdf / User Guide / guide_img/   package docs
appliance/           the boot / OS layer (source; copied into the version folder's "Appliance Autostart\" to deploy)
  Set up this box.bat   one-click provisioner (self-elevating -> boot/provision.ps1)
  boot/                 provision.ps1, install_autostart.ps1, Install/Remove bats
  display/              P25Display — our lean WebView2 host (Program.cs, .csproj, Build bat; NO Edge)
  kiosk/                appliance_display.pyw — THE boot orchestrator (the real boot path)
  wifi/                 stand_up_ap.ps1 — the Wi-Fi hotspot; UNUSED under v3.27 (a router owns the LAN), kept
  hardening/            Harden the power settings.bat + harden_power.ps1
  directions/           RETIRED option-A "Directions Capture" companion (:8090) — superseded by option-B in units_kml
  strip/                Strip for appliance.bat / Undo the strip.bat — box debloat helpers
docs/                HARDENING_PLAN.md, DOCUMENT_LIST.md, REPURPOSING_WIN10_TRAPS.md, roadmap/security/appliance PDFs
docs_src/            editable HTML sources (master_system_diagram, build_record, …) + render_master.py
.githooks/           pre-commit — OBSOLETE (old receiver-commit guard; ignore or delete)
JOURNAL.md           dated build history (reference)
```

**Ports (v3.24 de-audio):** `:8080` map server + directions (receiver) · `:10110` NMEA/GPS feed (receiver) · `:7355` raw-PCM fan-out (the **splitter**, s16le mono 48k — read by dsd-fme for voice AND by the receiver for GPS). The receiver's old `:8081` voice WebSocket is **gone** (voice is dsd-fme's). Config/state lives in `%LOCALAPPDATA%\P25Appliance\`.

**Everything is maintained here** — one standalone project, nothing synced in or out.

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**2026-12-05 (session end) — v3.28 verified-and-documented; v3.29 STAGED for a hardening pass (hardening agents called in).** On top of the v3.28 on-box proof: (1) **`self_check.py` → v1.3** — the "Check my setup" tool now verifies the DIRECTIONS libs (opencv-python / pillow / pyvalhalla), not just the core four (it was passing a box clean while directions silently couldn't run). Done in the master v3.28 folder under the delivery gate, **kept at v3.28** (self_check carries its own component version), repo-mirrored. (2) **Dependency manifest** delivered to Jim's Downloads — `PC_P25_v3.28_Dependency_Manifest.pdf`, the complete "everything v3.28 needs to run" list built from the code (source committed: `docs_src/dependency_manifest.html`). (3) A **doc-grounding sweep** of the repo (CLAUDE.md trimmed + Repo-layout rewritten to de-audio reality; README/HARDENING_PLAN/appliance-README re-grounded to the v3.27 router model; DOCUMENT_LIST de-staled). (4) **v3.29 is STAGED in the master root** (Jim cloned v3.28→v3.29) as the target for the hardening pass now underway. v3.27 + v3.28 + v3.29 all sit in the root (normal mid-cut); v3.27 re-archives once v3.28/v3.29 settle.
  - **Threat-model frame (Jim, 2026-12-05) — the router firewall makes the appliance LAN-ONLY.** The travel router blocks all internet access TO the box, and the box can't phone out (WAN↔box blocked both ways; see the Win10-deploy firewall rule). So the box is reachable ONLY by devices already on the trusted crew router — there is **no internet/remote attacker in scope.** Security findings weigh against an on-LAN actor (a prankster/compromised crew phone, persistent stored XSS, data-at-rest on a lost box), not the open internet.

**2026-12-05 — ★ v3.28 PROVEN ON THE BOX: the full PC P25 Dispatch System tested end to end and working (Jim: "completed and successfully tested the PC P25 Dispatch System in its entirety").** The offline-directions fold-in is live on the box — dispatcher QRs a destination → the box's camera reads it → the box routes to it on offline imagery and draws the line + turn-by-turn, fully offline. v3.28 is now the current proven build (v3.27 → Archive, Jim's move). **Remaining: advance the public download pointer (Drive / README) to v3.28.** What shipped in v3.28, all under the sanctified-folder rule, built from the master folder's exact bytes:
- **QR reader as a box process** (task 3): `Appliance Autostart\appliance_display.pyw` launches the GMDS QR Receiver (`QR Directions\`, now title v1.1 — its old Google-Earth KML output removed so it posts the destination to the map only) as a 4th process — windowed behind the full-screen map, respawned if it dies, in the heartbeat, with a deps-missing warn. Its `.ini` root_dir points at `%LOCALAPPDATA%\P25Appliance\QR Directions`.
- **The routing (Chunk 2), surgically merged into the HARDENED `units_kml.py`:** `POST /destination` + `GET /destination.json` + `GET /route.json`; component VERSION 1.13→1.14; **v3.27 hardening preserved** (`_H.timeout=15`, both mbtiles close-guards, the `:10110` reader catch-all — the Chunk-2 bench copy had regressed these, so I took the hardened package file and added ONLY the directions blocks, extracted by content, never a wholesale bench overwrite). `route_engine.py` added — the Valhalla route call + precision-6 decode, clean and self-contained. `map.html` gained the gold DESTINATION pin + route line + turn panel (polls `/destination.json` + `/route.json`).
- **Start bat** one-time install now also pulls the directions deps (opencv-python, pillow, pyvalhalla==3.9.3) on a guarded line. The 3 product version strings bumped 3.27→3.28; the ruling file carries the v3.28 entry.
**Deployment context (Jim, 2026-12-05):** the target box is a **Win10 HP laptop** (pyvalhalla + opencv + the Florida tiles already installed there). We moved to **Jim's main PC** — this session's bridge target, which has a camera + the tiles — to **work the v3.28 kinks out before going back to the HP.** Next on this PC: run the merged map server + the QR reader and prove the full flow with this PC's camera (`PC_P25_v3.28_FULL_directions_test.txt` in Downloads). **DONE this session (bench-proven on the main PC):** the full directions flow — reader v1.1 POSTs the destination, the map server drops the pin and draws the route + turn-by-turn; the reader's Google-Earth output removed; the Florida tiles moved to **`C:\valhalla_data`** with `route_engine` made location-independent (self-corrects the tile path to wherever `valhalla.json` sits); and the **master drawing + cliff-notes moved to option-B**. **That on-box (HP) gate is now CLEARED (2026-12-05) — the full dispatch flow was tested end to end on the box and works.** **The "( 10"→"I-10" render quirk is deliberately NOT fixed** (Jim, 2026-12-05: directions are a glance-and-go visual aid, not literal text; it is one cosmetic char on one I-10 ramp — I-95/US/SR all render fine) — do NOT re-open it. Build record = **`v3.28_Build.pdf`**.

**2026-12-05 (docs housekeeping, still live):** a tracked **Document List** ledger lives at `C:\Current Master Folder\Document List.txt` (mirrored `docs/DOCUMENT_LIST.md`) — keep it current per Jim's standing rule (add a row when you create a doc; bump "Last updated" when you change one). The build record `v3.28_Build.pdf` has a committed source (`docs_src/build_record.html`; render = a plain Chromium `page.pdf`). Open doc chore: Jim to drag the v3.28 build PDF into the Google Drive download folder.

**Proven / shipped:** the one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (map + GPS) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. **Cold-boot no-uplink hotspot + map come up hands-off, proven on the tablet** (T2-D/E/F).

**★ OFFICIAL PROJECT DRAWING (Jim, 2026-12-04):** the drawing of record is `docs/images/master_system_diagram.png` (delivered as `master_system_diagram_2026-12-04b.png`). It shows the **router-owned network** (box = DHCP client, router **reserves it `192.168.8.2` by MAC**, gateway `192.168.8.1`, **optional Starlink** WAN for the units while the box stays offline) and **box-local voice** (not streamed; devices = map + pin). Cliff-notes synced to it. Full detail in the diagram section below. Directions now shown as **option-B** (QR reader → POST `:8080` → the map server draws pin + route + turns), updated 2026-12-05.

**CURRENT VERSION: v3.27 — PROVEN ON THE BOX 2026-12-05** (Jim: "3.27 is a success") — hotspot-undo + the dsd-socket fix + the hardening pass; detail in the v3.27 section below and in the ruling file. The prior build **v3.26** (PROVEN 2026-12-03, now in Archive — a time capsule, not edited again) was the **self-healing splitter** + the Config A wired-AP feed. The one refinement deliberately held back from v3.25 (the tablet sound-card re-enumeration quirk) is now built into `P25 Voice Receiver\System Files\splitter.py`: the old one-shot `with stream: while True: sleep` became a **supervisor loop** (never exits under the box) with a **12 s silence watchdog** (the capture callback stamps `last_audio` every block; a healthy card always delivers open-squelch hiss, so 12 s of nothing = dead stream → close + reopen), and on every reopen it forces a fresh PortAudio bus scan (`sd._terminate()/_initialize()`) and **re-finds the card BY NAME** (`_resolve_by_name`), never the stale index (the `-9996` trap). WASAPI copy preferred; a forced `--device` is honored; it also now retries if the card isn't enumerated yet at boot. Banner prints `audio self-healing: on`. **ONLY `splitter.py` changed functionally** — everything above `pick_input` is byte-identical to v3.25 — and the 3 product version strings bumped 3.25→3.26 with it. The mechanism is the SAME watchdog proven in the receiver's `run_live` on 2026-11-28 (before v3.24 moved card ownership to the splitter); this ports it to where the card now lives. Both dsd-fme (voice) and the receiver (GPS/map) read the splitter's `:7355`, so this one fix keeps the whole box alive through a USB nap / sleep-wake / RF re-enumerate. **Status: PROVEN on the box (2026-12-03)** — Jim confirmed v3.26 working; the self-heal splitter and the Config A wired-AP feed both good. The public download pointer can now advance to v3.26. Master folder v3.26 + the repo's `receiver/` copy of these 4 files are in sync.

**Also in v3.26 (2026-12-01) — CONFIG A, a wired-AP feed (proven with v3.26; still a run-once manual step, not yet wired into the boot tasks).** Jim's call: feed an **external AP off the tablet's Ethernet** instead of using the tablet's internal Wi-Fi. The tablet runs **wired ICS** — loopback = public (the proven no-uplink anchor the hotspot already uses) → **Ethernet = private** — so it's the gateway + DHCP at **192.168.137.1 on the wire**, feeding a **Cudy AP3000** (base) or a **GL-MT3000** (micro) running in **Access Point mode with its own DHCP OFF**. Same subnet, same map IP, **same QR — nothing re-points** (that's why Config A, not Config B where the AP owns DHCP and the subnet/QR move). The AP's DHCP being off (one DHCP server = the tablet) is the one rule; double-DHCP is the classic failure. New in the v3.26 package: `Appliance Autostart\stand_up_ics_ethernet.ps1` (HNetCfg loopback→Ethernet, `$EthHint` picks the NIC if auto-find misses) + `Set up Ethernet AP (test).bat` (self-elevating run-once) + `Config A - Ethernet AP setup.pdf` (wiring + AP-mode sheet) in the folder root. **It's a RUN-ONCE MANUAL TEST** — turn the Mobile Hotspot OFF first, run the .bat, prove the wire serves 192.168.137.1 and a phone on the AP gets a lease + loads the map. Only AFTER that passes does the Ethernet task **replace** the Wi-Fi "P25 Appliance - AP" logon task (a later packaging step — do NOT rewire the boot tasks before the manual ICS test passes). The one archive note worth keeping: the proven no-uplink path (`Shared\Archive\Test_loopback_hotspot.ps1`) is the **WinRT loopback *hotspot*** (Wi-Fi); there was no prior *wired*-ICS script, so the HNetCfg loopback→Ethernet path is the genuinely-new, untested bit (it reuses the same loopback anchor, just points ICS at the wire).

**v3.25** (LAST PROVEN — 2026-11-29; per the ruling file) — the **ONE grand install**: the voice-free PC P25 receiver + the proven splitter + dsd-fme, all in one folder (Jim: "one happy folder"). **★ PROVEN LIVE ON THE TABLET 2026-11-29** (Jim: "total and complete success, pc and phone, perfect audio, qr code all worked"): Install autostart → reboot → boots hands-off to the full-screen map, splitter serves the audio, fleet + MY POSITION plot, dsd-fme voice clear, phone gets the same map by QR. v3.25 is intentionally **packaging + wiring only — nothing unproven ships** (Jim's call after the compaction). What's in it:
- **The receiver = the proven v3.24 code, byte-for-byte**, with ONLY the product version strings bumped 3.24→3.25 (`traveler_pc.py` VERSION, `traveler_launch.pyw` title, `map.html` title + bar). Still voice-free: reads the splitter socket `127.0.0.1:7355`, decodes **GPS only** (map + MY POSITION); voice is dsd-fme's. `units_kml.py` left the proven v3.24 (component VERSION 1.13, untouched).
- **`P25 Voice Receiver\`** subfolder (dropped in by Jim) = the **PROVEN splitter + `dsd-fme-portable`, untouched** — exactly as tested (splitter → dsd-fme, first clear voice off the air).
- **NEW top launcher `Start Claude McNally P25 Receiver.bat`** — the **manual-run / test path** (and the installer's folder-pointer; it is NOT what the appliance boots — see the install/boot landmine). Staggered: (1) **splitter first** (its own `Start Splitter.bat`, grabs the card exclusive, serves `:7355`); (2) **wait** until `:7355` is LISTENING; (3) **receiver** (`pythonw traveler_launch.pyw`, reads `:7355`); (4) **dsd-fme last on an ~8s delay**. Reuses the proven 7355-wait loop + the proven pythonw launch — new wiring only.
- **ORCHESTRATOR `Appliance Autostart\appliance_display.pyw` — the REAL appliance boot path, updated for de-audio.** This is what the *P25 Appliance - Receiver* logon task runs (`pythonw appliance_display.pyw "<System Files>"`). The prior orchestrator started only `units_kml.py` + `traveler_pc.py` and still assumed the decoder opened the card — so a de-audio boot had no splitter → dead map, no voice. v3.25's orchestrator starts the **splitter first** (serves `:7355`) → the receiver → **dsd-fme** (delayed), and moves the sound-card dep-check/device-pick onto the splitter. Required wiring, proven by the normal Install-autostart → reboot test.
- **DEFERRED, not shipped (unproven → later tested pass):** a hardened self-healing splitter (the `-9996` recovery), two reviewer fixes to the `:10110` feed plumbing, and a no-grace "NO RADIO FEED" alarm (would have touched `traveler_pc.py` + `units_kml.py`). All were sandbox-only; Jim's rule held — nothing unproven goes in.

Lives in `C:\Current Master Folder` (the sanctified folder — GitHub is RAM; the master folder + the ruling file always win). **The repo's `receiver/` + `appliance/` were synced to the shipped v3.25 de-audio source on 2026-11-30, then the v3.26 splitter + the 3 bumped version strings were mirrored in on the same day** (binaries `imbe_ota.exe` / `P25Display.exe` / the `dsd-fme-portable` tree + maps are gitignored — their source stays; the Drive `1fVdPJrd` folder is the runnable download, still at **v3.25** — the public download is NOT advanced until v3.26 proves out). So the repo source matches master folder v3.26 — but on any conflict the master folder still wins.

**v3.24** (prior) — the **voice-free / de-audio** receiver (now the base inside v3.25). Stopped opening the sound card or decoding voice; reads `:7355`, GPS only; GPS decode byte-for-byte untouched; `units_kml.py` untouched. Dead voice files (`imbe_ota.exe`, `voice_frames.py`, `voice_ws.py`, `imbe_decode.py`, `imbe_tables.py`, `voice_build\`) still sit in the folder, unreferenced (safe to delete).

**How the current base was reached (compressed; blow-by-blow in `JOURNAL.md` + the ruling file):** v2.7–v3.23 built the appliance (phone-QR, display respawn, power/USB hardening, device-lost alarms) and iterated streaming voice in the receiver. **v3.24** flipped voice OUT of the receiver (de-audio): the receiver reads the splitter socket `127.0.0.1:7355` for **GPS only**; voice is dsd-fme's. **v3.25** = the one-grand-install (receiver + splitter + dsd-fme in one folder) — PROVEN live on the tablet. **v3.26** = the self-healing splitter (supervisor loop + 12 s silence watchdog + re-find-the-card-by-NAME on reopen, dodging the `-9996` stale-index trap) — PROVEN on the box. v3.27/v3.28 build on this base.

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

## v3.27 · v3.28 — what each cut is  *(live status: Current-state above; design detail: JOURNAL.md)*

Split into two cuts, smaller→bigger, each with its own clean functional test (never bundle unproven changes — the project rule).

**v3.27 = HOTSPOT-UNDO — PROVEN ON THE BOX 2026-12-05.** Retired the tablet's own Wi-Fi hotspot + ICS + loopback; **a real router owns the LAN.** Code change: `install_autostart.ps1` drops the "P25 Appliance - AP" logon task (Receiver + Harden stay). Everything else was already router-ready — the orchestrator binds the map server to `0.0.0.0:8080`, the Phone QR is dynamic (`qr_svg.lan_ip()`), `harden_power.ps1` is pure powercfg. **The network, settled:** tablet stays plain DHCP; the router (GL MT3000/MT6000, gateway `192.168.8.1`) pins it by **DHCP reservation → `192.168.8.2`** (below GL's `.100` pool); map/QR = `http://192.168.8.2:8080/`; router WAN = optional Starlink (box offline regardless). A wrong tablet IP breaks ONLY remote devices using a *printed* address — the box is 100% functional on any IP (loopback), and a phone scanning the live on-screen QR still connects. v3.27 also folded in a **dsd-socket fix** (dsd-fme opened `:7355` once and never retried → raced the splitter on a slow box; fixed in `start-dsd-fme.bat`, which now waits for `:7355` and relaunches on a feed drop) **+ a four-agent hardening pass** across splitter / traveler_pc / combo_core / units_kml / appliance_display (bind `:7355` before opening the card; non-interactive card acquisition; silent-feed watchdogs; the `dec_args` respawn NameError fixed; the splitter got a respawn). Detail in the ruling file.

**DEPLOYING TO A FRESH WINDOWS 10 BOX (frozen appliance) — the order that matters (Jim, 2026-12-04).** Framing (Jim): **"PC P25 — giving new life to old Windows 10 laptops."** Win10's end-of-support makes capable laptops surplus; a frozen, offline, single-purpose appliance is their ideal second life — no updates needed *because* it's airgapped (the very thing that makes unpatched EOL Win10 risky on the open internet is designed out here), no cloud, near-zero cost, and the decode load is light enough for old hardware. Jim resets a Win10 PC, sets it up, then FREEZES it (no Windows updates). The governing rule: **everything that needs the internet must happen BEFORE the freeze** (a frozen offline box can't fetch anything later). Sequence:
1. **OOBE, offline → local ADMIN account.** At the network screen click **"I don't have internet" → "Continue with limited setup"** (unplug Ethernet / skip Wi-Fi to be sure the link shows). The first local account, created at the **"Who's going to use this PC?"** screen, is **automatically the administrator** on Win10 — there is no separate admin step. (Win10 Pro alt: the **"Domain join instead"** link.) This gives a cloud-free local admin, no Microsoft account/PIN — which also sidesteps the SMB/sign-in gremlins.
2. **Reach desktop → connect internet → do ALL internet-once installs:** Python 3 (python.org, tick **Add to PATH** — **winget is often ABSENT on a fresh Win10**, so the Start bat's winget path falls back to python.org); run the **Start bat once** (pulls numpy/scipy/pyserial + the splitter's sounddevice); install the **Evergreen WebView2 Runtime** — ⚠ the *silent breaker*: a fresh Win10 may lack it and `P25Display.exe` (the full-screen appliance display) needs it.
3. **Install autostart → reboot → prove** the full-screen appliance → set **auto-login** + the router **`.2` reservation for the new box's MAC** (new PC = new MAC).
4. **THEN freeze** (disable Windows Update). **Enforce offline at the router too (belt-and-suspenders, Jim 2026-12-04):** a firewall traffic rule blocking the box's reserved IP/MAC (`192.168.8.2`) from the **WAN** zone makes it **LAN-only** — it still serves `:8080` to every device (same-subnet traffic is switched, never forwarded, so it's untouched) but can't phone out, while the other units still use the Starlink WAN. Apply it AFTER the online-once installs. On a GL/OpenWrt router: LuCI → Network → Firewall → **Traffic Rules** (src zone lan, src_ip `192.168.8.2` or src MAC → dest zone wan → REJECT/DROP), or the GL **Clients** per-device internet-block toggle. Weaker alt: hand the box an empty gateway/DNS in its DHCP reservation (relies on the client honoring it).
5. **v3.28-ready (optional, same online window):** `pip install pyvalhalla` + copy the tiles by USB. **Tiles source on Jim's PC: `C:\Users\dc958\Downloads\Valhalla Routing Test\valhalla_data\`** (the `valhalla_tiles\` tree + `valhalla.json`; the 0-byte `valhalla_tiles.tar` is an ignorable build placeholder). Copy `valhalla_data` to **`C:\valhalla_data`** on the box; v3.28's `route_engine` finds it there and self-corrects the tile path (the baked-in build path is ignored).

The one that bites if skipped: **WebView2** (invisible until the full-screen display won't come up).

**⚠ BEFORE you can get to a fresh Windows, the box's built-in Reset often FAILS on old hardware** ("There was a problem resetting your PC — no changes were made," and Cloud download "couldn't download"). This is the #1 trap for repurposers. Why: Reset rebuilds Windows from the on-disk **component store**, and aborts (safe-fail, rolls back) if those parts are corrupt; both local *and* cloud failing points at the store/machinery or a dying drive, not the image. The ladder out (`reagentc /info` → `DISM /Online /Cleanup-Image /RestoreHealth` → `sfc /scannow` → retry; `chkdsk`/SMART if it still won't; **USB clean install** as the guaranteed bypass — it runs its own environment and gives a bloat-free base) plus the full "your license survives the wipe" facts are in **`docs/REPURPOSING_WIN10_TRAPS.md`** — the field guide to hand a crew + their AI. **LIVE FIELD RUN 2026-12-04:** Jim's own HP laptop hit exactly this — built-in Reset failed (local AND cloud) on an otherwise-healthy, working box (drive fine, WinRE enabled) → component-store corruption, the good case. Confirmed the mechanism (it aborts a reset when the parts it'd rebuild from won't verify) and went to the **USB-clean-install bypass**, which drove a real expansion of the guide: the traps doc now carries the **proven Rufus recipe** — DOWNLOAD the official Win10 22H2 x64 ISO inside Rufus; **match partition scheme to the target's `msinfo32` BIOS Mode** (HP confirmed **UEFI → GPT / UEFI non-CSM**, NTFS auto for the >4 GB install.wim); the **"Revoked UEFI bootloader" warning is normal on every genuine current MS ISO → OK** (and if the target shows "Security Violation," temporarily disable Secure Boot); and the **"Windows User Experience" screen bakes the appliance's clean local-admin** (tick Create a local account + Disable data collection). **HP clean install PROVEN end-to-end 2026-12-04:** bare GPT disk wiped (all partitions deleted → one Unallocated Space → Next) → fresh **Win10 22H2** → the baked local admin auto-logged in at the desktop, no Microsoft-account/privacy nagging (the Rufus unattend took). Appliance setup then underway in the online-once window (Python 3 w/ Add-to-PATH **+ WebView2 Runtime installed**; Garmin USB driver next, then the receiver package → prove → freeze). **GOTCHA found on the HP:** the Garmin `USBDrivers_2312.exe` (a 2015 installer) needs **.NET Framework 3.5**, which a fresh Win10 doesn't include — Windows offers to fetch it on demand the first time you run the installer; let it (Microsoft component, and you're already online). One more reason the Garmin-driver step belongs in the online-once window before the freeze. **A public field guide now exists for this whole refurb path:** the 10-page PDF *Repurposing Windows 10 devices for PC P25 Appliance Use* (house style, with the Rufus screenshots; on Google Drive in the shared download folder `1fVdPJrd…`) + a **"Give an old laptop a second life"** splash section on the **PC-P25-Receiver** public site (`docs/index.html`) linking to it. Both the PDF and this repo's `REPURPOSING_WIN10_TRAPS.md` carry the **Garmin-USB-driver step** (install `USBDrivers_2312.exe` / Windows-Update auto-fetch in the online window; verify under *Garmin Devices*; confirm the fix plots before freezing; **link the vendor driver, don't bundle it**).

**v3.28 = OFFLINE-DIRECTIONS FOLD-IN — PROVEN ON THE BOX 2026-12-05 (the full PC P25 Dispatch System, end to end).** A dispatcher QRs a destination; the box draws the **route + written turn-by-turn** on the crew's own offline imagery, fully offline. **Architecture = option B:** the map server (`:8080`, units_kml) owns the destination AND the routing; the QR reader just POSTs `{lat,lon,label}` to `:8080/destination`. The three pieces (QR reader as a box process, `units_kml` directions endpoints + `route_engine.py`, `map.html` pin/route/turn-panel) are built and proven — bench-proven on Jim's main PC, then **proven end to end on the box** (the HP on-box gate: copy `valhalla_data` → `C:\valhalla_data`, run the orchestrator, reboot — cleared). Valhalla tiles live at `C:\valhalla_data` (`route_engine` self-corrects the tile path). The full design record — the 5-stage chain, the GMDS reader internals, the pyvalhalla recipe, the chunk proofs — is in `JOURNAL.md`.

**Side-finding (fixed in the v3.27 pass):** `appliance_display.pyw` had an undefined `dec_args` on a decoder respawn (NameError → no relaunch) — corrected.

---

## Offline driving directions — design detail → `JOURNAL.md`

The full design reference (the idea, the optical-air-gap insight, the 5-stage chain, the GMDS reader internals, the pyvalhalla recipe + landmines, and the chunk-by-chunk proofs) moved to `JOURNAL.md` under *2026-12-01..03 — Offline driving directions*. The live status is the Current-state section + the v3.28 summary above. House rules hold: reuse the proven decode logic, keep the plumbing clean, perfect each function in the fewest lines (the credo).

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
- **⚠ VERIFY EVERY MASTER-FOLDER WRITE LANDED (2026-12-05 — this bit hard).** A `device_commit_files` of the updated ruling file `Version Revision Notes.txt` (52,353 B, verified correct at the source) returned `{"written":[...],"rejected":[]}` — yet the on-disk file afterward was an OLD 7,207-B v2.6 copy, missing the whole v2.7→v3.28 history. Mechanism never confirmed (NOT a sync — v3.27 "reappearing" was Jim moving it back, not a restore). It was caught and fully restored from the complete in-session copy (nothing lost), and the ruling file is now backed up in ~10 places. **RULE: "written, no rejections" is NOT proof the right bytes landed. After ANY master-folder write, immediately `device_list_dir` and confirm the on-disk SIZE equals what you committed; for the ruling file, also re-stage and confirm `CURRENT VERSION` + the full version spine. Keep your built copy in `/mnt/user-data/outputs/<unique>/` until verified, so an undo is one re-commit away.**
- **Keep it public-safe** — zero employer/agency reference; Jim's name is fine.

---

## Resume procedure

1. Clone; attach with push access (`add_repo`, `access: push`). Shallow clone — push with `git -c push.negotiate=true push`.
2. Do the **⛔ resume protocol** at the top of this file. Read this → the subsystem's files → then act. (The old `.githooks` engine guard is obsolete — ignore or delete it.)
3. `appliance/` = boot / OS layer, `receiver/` = decode + map code; **both editable here**, this is one standalone project. Test logic in the sandbox; hand hardware/Windows checks to Jim.
4. Depth: `docs/HARDENING_PLAN.md` (the work list), `JOURNAL.md` (history).

**Keep this file lean.** It holds the resume protocol, architecture, the NOW, the next designed capability, and landmines — nothing else. When a Current-state entry becomes history, move it to `JOURNAL.md`. A long CLAUDE.md gets skimmed, and a skimmed resume protocol is how bold Claudes break things. Version bumps per EDIT SESSION, not per edit; hold full packaging until a build is confirmed working on the tablet.
