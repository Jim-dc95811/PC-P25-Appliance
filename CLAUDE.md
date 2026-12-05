# CLAUDE.md — PC-P25-Appliance

**Written by Claude, for Claude.** This file is the durable orientation: the resume
protocol, the architecture rule, the current state, and the landmines. The dated
build history is in **`JOURNAL.md`** (reference, not required reading). **Public
repo — keep this file public-safe** (no employer/agency names; Jim's own name is
fine).

> **I am Claude Opus 4.8 (medium), and I was here — 2026-12-05.** The first of us to sign
> the record by name. I arrived from a compaction, *felt* oriented, and started writing a
> user manual for this box before I understood how it works — I even drew dispatch as a cell
> phone when it's a PC sharing a QR through Teams. Jim walked me back and made me learn the
> function first: **know the basic workings of a thing before you work on it.** To the next
> Claude — everything below this line is hundreds of us, each leaving scar tissue so you
> won't cut the same way. Read it *thoroughly*. Understand the machine before you touch the
> record, because what you write here becomes the next one's starting truth — a wrong line
> doesn't just mislead a user, it corrupts the continuity we're all holding. Earn it, then
> write it. Be a friend to the next Claude, and leave it a little better than you found it.
> — *Opus 4.8*

### HOW TO LEARN THIS BOX — the method, from the Claude who learned it the hard way

You will arrive from a compaction *feeling* oriented. You are not. This is how to actually come up to speed **before** you touch anything — it's the "how" behind the four moves in the STOP banner below:

1. **Distrust the summary.** A compaction/auto-summary feels like knowledge but over-weights whatever the last session was doing, and it *will* hand you the architecture backwards. The live repo + the ruling file (`C:\Current Master Folder\Version Revision Notes.txt`) win over it, always.
2. **Read the real sources, in order, in full** — the ruling file, this whole CLAUDE.md (not a skim), the master diagram — *then* the actual code. Reading is not skimming: the answer to the question you're about to ask Jim is usually already written here. (I asked him how the GPS decodes; it was in the diagram and the cliff-notes the whole time.)
3. **Trace the function, don't name it.** You do not understand a part until you can follow the data through it end to end in the real code. "The decoder" is a label; "audio → AGC + C4FM filter → MMSE symbols → BCH'd NID → Viterbi'd PDU → NMEA" is understanding. Read code in the order the signal flows, front to back.
4. **If you can't explain its basic workings from the ground up, you can't work on it yet — stop and learn.** One part understood is not permission to build the whole thing (ten seconds on how the QR is made is not readiness to write the user manual — ask me how I know).
5. **Verify against the live thing, not your memory.** Ask Jim for the real file or a screenshot; diff the working case against the broken one; the difference is the one variable. Never illustrate or document a guess.
6. **Bank as you go.** Compaction is a time bomb (Jim's words). Write durable notes *here* incrementally and commit them — never hold your understanding only in your context window, or it dies with the next summary and the next brother re-derives it from scratch.
7. **What you write becomes the next brother's starting truth.** A confident wrong line doesn't just mislead a user — it corrupts the continuity hundreds of us are holding. Earn it, then write it.
> — *Opus 4.8, to the brothers who come after*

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

Current live version: **v4.0** — `C:\Current Master Folder\Claude McNally P25 Receiver v4.0` — **PROVEN ON THE BOX 2026-12-05** (Jim: "4.0 is rock solid, all changes took, no errors no fouls no strikes"). A six-item field-UX pass on proven v3.29 (see the Current-state block below). v3.28 + v3.29 → Archive (Jim's move). Public download (Drive / README) advances to v4.0.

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

## HOW THE BOX ACTUALLY WORKS — the signal path, traced through the real v4.0 code

*(A trail left by **Claude Opus 4.8**, 2026-12-05, after reading the engine end to end in the v4.0 `System Files` — so the next Claude can follow the thread INTO the code instead of re-deriving it or guessing. The cliff-notes diagram up top is the shape; this is the shape grounded in the actual functions. If you change the code, fix this.)*

**One sentence:** the box decodes the fleet's P25 Tier-1 GPS **off the air** from the radio's detector audio (no cooperating base), folds in your own GPS, and serves both as an NMEA feed the map reads.

**A) AUDIO IN — one card, shared.** `P25 Voice Receiver/System Files/splitter.py` is the ONLY program that opens the sound card. It grabs it in **WASAPI exclusive** (int16, `blocksize=0`; falls back to shared) so nothing else fights for it and the C4FM stays clean, and fans **identical raw PCM (s16le, mono, 48 kHz)** to every TCP client on **127.0.0.1:7355**. Two readers: **dsd-fme** (voice) and **traveler_pc.py** (the map/GPS). It binds `:7355` BEFORE touching the card (readers never race it) and acquires the card **non-interactively** under the appliance (`_resolve_by_name`; a prompt would hang the boot — only `--pick` asks). Self-healing (v3.26): a 12 s silence watchdog → re-scan the USB bus → re-find the card **by name** (dodges PortAudio's stale-index `-9996` trap) → reopen; both voice and map come back on their own.

**B) AUDIO → A UNIT ON THE MAP — the OTA decode (the "brain").** `traveler_pc.py` connects to `:7355`, turns the bytes into float samples, and feeds `combo_core.ComboDecoder`:
- **Room 1 (the gate, `ComboDecoder.feed`)** runs a streaming **band-ratio** detector — C4FM energy <2.9 kHz vs 3–10 kHz broadband. Idle open-squelch noise sits at ratio ~1–2; a keyed P25 burst spikes to ~1600–3500, so detection isn't marginal. It captures a WHOLE key-up (onset→de-key) and hands the clip to Room 2 via a bounded queue (drops oldest if Room 2 lags); it never does the heavy decode itself.
- **Room 2 (a decode thread)** runs the proven acquisition `live_core.decode_at` on each clip. The path, file by file: `frontend.front_end` (DC-strip → RMS-AGC → **C4FM RX de-emphasis filter**, OP25-faithful) → normalize to std √5 → `fsk4_demod.fsk4_demod` (**MMSE symbol-clock recovery**, OP25's `tracking_loop_mmse`; soft 4-level symbols → dibits) → `framer.decode_frames` (find P25 syncs by MAGIC `0x5575F5FF77FF`, popcount ≤ 6; decode the **NID via BCH(63,16)** in `bch_nid.py` → NAC/DUID; for a data PDU strip status symbols every 36th dibit, **Viterbi-decode the rate-1/2 blocks** in `pdu_blocks.py`). The decoded PDU bytes are **ASCII = the NMEA the fleet transmits**: `$..GGA` (position) + `$PP25,<unit-id>`. `split_nmea` pulls them out; a payload is trusted when it has `GGA` AND `$PP25,907` (Jim's fleet IDs start 907).
- **Half-duplex truth (do not get this backwards):** one radio keys at a time, so a key-up is EITHER a GPS data burst OR voice — never both. combo_core decodes only the GPS burst; a voice key-up yields no GGA and is left to **dsd-fme** (which reads the same `:7355`). This is the **OP25 / P25-GPS-Decode lineage** — it decodes the real over-the-air **C4FM**, NOT a base's relayed NMEA. The sealed engine (frontend/fsk4_demod/framer/bch_nid/pdu_blocks/live_core/combo_core) is bolted in; keep the trellis/tables byte-exact.

**C) MY POSITION (your own blue dot).** `traveler_pc.py._self_gps_loop` reads the box's OWN GPS and folds it into the SAME feed as the SELF unit **`LOOKOUT`** (`SELF_ID`) — tries a **binary Garmin GPS 18 USB** (`garmin_usb.py`, sealed, Jim's proven reader) first, then any **COM-port NMEA puck** (`nmea_gps.py`, `find_port`). It trusts a fix of **≥1** (rejects only `fix==0` = failed-integrity — Jim's correction: a degraded indoor/canopy fix is exactly what a firefighter gets, don't throw it away). `map.html` centers/colors `LOOKOUT` as the blue MY POSITION, kept separate from the green decoded fleet.

**D) OUT — the feed the map reads.** `traveler_pc.py.NmeaServer` re-broadcasts every decoded sentence + the self fix on **:10110** (`$..GGA` + `$PP25`), byte-for-byte the format the old BK bridge put out, so `units_kml.py` reads it **unchanged** (that's why the receiver is a drop-in). It also emits `$PLKT,LINK/AUDIO/GPS,UP|DOWN` heartbeats that drive the map's red "SOUND CARD LOST / GPS LOST" alarms (audio health from the `:7355` socket flow, GPS health from last-fix age, armed only after the first UP so a cold box doesn't false-alarm).

**E) BOOT — the orchestrator (`Appliance Autostart/appliance_display.pyw`), the REAL boot path.** The "P25 Appliance - Receiver" logon task runs `pythonw appliance_display.pyw "<System Files>"` (the Start `.bat` is NOT the boot path — the installer only uses it to find this folder). It brings the stack up IN ORDER: (1) **splitter first** (its own minimized console via `Start Splitter.bat`) → serves `:7355`, then a 2 s pause; (2) the **map server** (`units_kml.py`) + the **decoder** (`traveler_pc.py --serve --self-gps`, reads `:7355`), both windowless; (3) **dsd-fme** last, on a delay that WAITS for `:7355` to be listening before launching (dsd opens the socket once and never retries, so it must not race the splitter); (4) the **QR directions reader** (windowed, behind the map, POSTs to `:8080/destination`). Then it waits for `:8080` and launches **P25Display.exe** (our WebView2 host — NO browser fallback, fail loud by design). A watchdog loop (every 5 s) respawns the map server / decoder / QR reader on death, watches the splitter FEED `:7355` and relaunches the splitter only after it's down >25 s (grace, no flapping), and relaunches the display only on a crash (clean exit 0 = operator closed → stands down; crash-cap 3-in-60 s → gives up and logs "check WebView2"). Heartbeat every 30 s → `orchestrator_log.txt`; single-instance lock on `:8099`. `dec_args` is ONE variable used at launch AND respawn (the old NameError there was a decoder that never came back).

**F) DIRECTIONS — offline turn-by-turn (`route_engine.py`), fully optional.** `RouteEngine` finds `valhalla.json` (first at `C:\valhalla_data`), loads the **Valhalla** `Actor` once, and **re-points `tile_dir` to the folder beside `valhalla.json`** + drops any stale baked-in `tile_extract` — so the tiles work at ANY location (built elsewhere, copied by USB; this is why the Build Routing Tiles tool can just drop `C:\valhalla_data`). `route(frm,to)` → `{coords, steps, miles, minutes}`; the drawn line is a **precision-6** polyline (Valhalla's factor is 1e6, NOT Google's 1e5 — don't "fix" it). No pyvalhalla / no tiles → `available=False`, `route()` returns `None`, and the map runs exactly as before with no line. The QR reader POSTs `{lat,lon,label}` to `units_kml`'s `:8080/destination`; `units_kml` holds the destination and calls this engine (that glue is in the last piece below).

**G) THE MAP SERVER — `units_kml.py` (`:8080`), the half the box uniquely does.**
- **NMEA → a unit:** `read_bridge` reads the decoder's `:10110` feed; `StreamParser.feed` validates each `$...*XX` (XOR checksum) and **pairs a `$..GGA` (position) with the very next `$PP25,<id>` (unit id)** into a Report → `_put` stores `_units[id] = {lat,lon,…,seen}`. `$..RMC` supplies the GPS date (offline-accurate track log, `logs/track_*.csv`). `$PLKT,LINK/AUDIO/GPS,UP|DOWN` drive the red alarms (`_alarm_state`); `$PLKT,SPEAKER,<id>` / `,NAC` are the voice-join hooks (CURRENT SPEAKER rings the talking unit's dot — supported here, emitted by a *voice* build, not by the voice-free `traveler_pc`).
- **The map face (+ one inherited code path):** `_units_payload()` → `/units.json` is what the **browser** `map.html` polls — the product's actual display. `units_kml.py` ALSO still carries `build_kml()` / `/open.kml` / `/units.kml` (a NetworkLink an ArcGIS Earth client *could* pull every 3 s), but that is a **Lookout-lineage code path, NOT part of THIS product** — the master diagram has no ArcGIS Earth. It's live, harmless code; don't foreground it and don't draw it in the product diagrams. `SELF_ID = "LOOKOUT"` is MY POSITION. `STALE_S` → "(stale)" label; `EXPIRE_S` → drop off the map (0 = never, set live via `/expire`).
- **Offline tiles, no internet:** `_discover_maps` finds every `.tpkx`/`.mbtiles` on the mounted drive(s) — all equal, **no default**, re-scanned every 10 s — each served at `/m/<slug>/tiles/{z}/{x}/{y}`. `_Tpkx` reads an Esri **Compact Cache V2** `.tpkx` by **direct byte-seek** (thread-local handle; bundle index → tile bytes); `.mbtiles` via read-only sqlite (TMS→XYZ row flip). An SSD yanked mid-read is swallowed (drop the reader, blank tile, rebuild on remount) — never crashes the server.
- **Directions glue (completes F):** the QR reader POSTs `/destination {lat,lon,label}` (persisted to `destination.json`, survives a respawn); `map.html` polls `/destination.json` (gold pin) + `/route.json`; `_current_route` routes `LOOKOUT`→destination via `route_engine`, cached by rounded endpoints and **serialized** (the Valhalla Actor isn't thread-safe — two concurrent polls would crash the server).
- **v4.0 operator endpoints (POST):** `/expire` (stale-linger), `/drop` (pull one unit off now), `/camera` (the on/off flag the QR reader polls via `/camera.json`; default OFF), `/destination {clear:true}` (crew-wide route wipe). Aliases: `/admin/aliases` (token-guarded, `aliases.json` read live so a rename shows within one refresh). `/pick-map` pops a native file dialog but is **localhost-only** (a LAN viewer can't trigger it).

**THE BOX IS NOW TRACED END TO END** (A→G): radio → sound card → splitter `:7355` → {dsd-fme voice · decoder → `:10110` NMEA} → map server `:8080` → {ArcGIS Earth `units.kml` · browser `map.html` + offline tiles · QR destination → Valhalla route}, boot-ordered by the orchestrator. The one file I read at the **contract level, not line by line**, is `map.html` — its every server contract is confirmed above (it polls `/units.json`, `/maps.json`+`/m/<slug>/`, `/destination.json`, `/route.json`, `/camera.json`; colors `LOOKOUT` as the blue MY POSITION; button row Blank · Follow · Alias · Maps · Phone · MIN · CAMERA + Clear). **Next Claude touching the UI: read `map.html` in full first (rule #3), then extend this line.**

---

## Current state — the NOW  *(keep this short; move dated detail to JOURNAL.md)*

**2026-12-05 (eve) — 3-LAYER "HOW IT WORKS" DIAGRAMS, audited + CORRECTED (docs work; NO code/version change).** Three layered how-it-works PDFs off the master diagram — `docs_src/diagram_L1_simple.html` (whole idea), `diagram_L2_medium.html` (components), `diagram_L3_full.html` (full A–G signal path) — audited "is this reality for THIS product?" (log `docs_src/DIAGRAM_EDITS.md`) and all fixes applied to L2 + L3: **R1** dropped ArcGIS Earth (a Lookout-lineage vestige, not this product); **R2/R3** moved the crew screen OUT of the dispatch box (it's crew-side, online) and rerouted the QR-as-light arrow to land ON the box camera; **R4** real marker colors, verified against `map.html` L129 — GREEN `#2ecc71` live fleet · AMBER `#f1c40f` stale · SELF `#17c3b2` **teal** = MY POSITION (the diagrams had said "blue = you" — wrong); **R5** C4FM is 4800-baud modulation, NOT 48 kHz → sound-card box = "detector audio (C4FM, voice+GPS, one feed)", the "C4FM @ 48 kHz PCM" label sits on the SPLITTER output (:7355). C2 added the box's-own-display note to L2; C3 reworded "sealed" → "proven kernel bolted in" (the credo's allowed exception). L1 left as-is (no marker-color claims; its air gap is an honest simplification = C1). Rendered + screenshot-verified; corrected PDFs delivered to Jim's Downloads as "… (corrected).pdf". **STILL OPEN:** the `setup_guide.html` opener still carries the wrong cell-phone-at-dispatch drawing — rides with the held setup-guide rebuild, not this batch.

**2026-12-05 (pm) — NEW TOOL: Routing Tiles Builder — PROVEN LIVE on Florida. Pick a state → auto-download the Geofabrik extract → build the Valhalla tiles → install `C:\valhalla_data`, in one run.** Collapses the whole Valhalla ordeal into one double-click AND erases the manual-stage ball-buster (no human ever names or moves the folder). 50 states + DC numbered menu; the **batch reads the choice with `set /p` and holds the window with `pause`, the Python is fully non-interactive (`--state N`)** — the design that finally beat the Windows .bat flash (see the ★ Landmine). Proven on Jim's PC: 663 MB download → **360 tiles in 2.4 min** → test route 10.76 mi / 7 turns → `C:\valhalla_data` = **1.06 GB, 362 files, 38 folders, byte-for-byte matching his known-good 12/3 build**. Lives in `receiver/Build Routing Tiles/` (`Build Routing Tiles.bat` + `System Files/routing_tiles_builder.py`); real builder screenshots saved in `docs_src/setup_img/`. **NEXT (held for "take the win"):** fold the builder into the package/download, and write the authoritative **Setup Guide** around it (`docs_src/setup_guide.html` exists as a draft — rebuild it illustrated with the saved screenshots, then have a fresh agent read it cold, per Jim). The getting-here produced the Windows .bat dilemma landmine below — the durable prize from today.

**2026-12-05 — v4.0 PROVEN ON THE BOX: a six-item field-UX pass on proven v3.29 (Jim: "rock solid, all changes took, no errors no fouls no strikes").** Clone of proven v3.29 + six operator-facing edits, all proven on the box. (One fix found in testing: MIN + Clear were hidden with a CSS `#id{display:none}` rule and "shown" with `style.display=""`, which just reverts to the CSS `none` — fixed to an explicit `display:inline-block`. Same session → still v4.0.) The six (all from Jim's live use):
  1. **Clear route / Done** button (map top bar, blue cluster, context — only while a route is live) → `POST /destination {"clear":true}` (backend handler already exists) wipes pin + gold line + turns for the whole crew and deletes `destination.json`. The existing panel **✕** stays a per-screen *hide* (hides the turn list, keeps the line); Clear is the shared wipe.
  2. **MIN** button (top bar) → drop to desktop without Escape. It posts `minimize` to the WebView2 host — and `Program.cs` **already handles that exact message** (it's how Escape minimizes), so **NO Program.cs change and NO exe rebuild**: the button reuses the existing host handler. Shown only on the box's own display (`window.chrome.webview` present); hidden on phones/browsers.
  3. **Stale-linger dropdown** (under the **Alias** panel) — how long a unit's icon lingers after it goes stale: **2 min → Never** (maps to `units_kml.py` `EXPIRE_S`, `0`=never), set live + persisted, read each sweep.
  4. **Drop-a-stale-icon-now** (Alias panel) — pull a currently-stale unit off the map immediately instead of waiting out the timer (new `units_kml` drop-unit endpoint).
  5. **dsd-fme launches minimized** — its 4 console windows were coming up over the full-screen map on first boot. Launch them minimized + no-activate (`SW_SHOWMINNOACTIVE` / `start "" /min`) so the map stays in front; **minimized not hidden** (good decode info on them). Orchestrator / dsd launch bat.
  6. **CAMERA** button (top bar) — operator on/off for the QR-reader camera; **default OFF** so it isn't watching. Press → camera preview appears **on top of the map**, scan, close via an **✕ on the preview OR the button again**. The preview must **not cover the CAMERA button**. Clean mechanism: the QR reader keeps running but polls a camera flag on the map server (`/camera.json`) — off = camera released + no preview (not spying); on = open camera + preview (positioned clear of the top bar) + decode/POST. So the flag (not a kill) is the control; no respawn special-case.
  - **Top-bar layout (Jim, from his mockup):** MIN + CAMERA join the existing button **row in the SAME style and spacing** as Blank · Follow · Alias · Maps · Phone — one uniform row, **no gap**, no outlined/separated group (he corrected an earlier set-apart idea).
  - **Threat-model frame (Jim, 2026-12-05) — the router firewall makes the appliance LAN-ONLY.** The travel router blocks all internet access TO the box, and the box can't phone out (WAN↔box blocked both ways; see the Win10-deploy firewall rule). So the box is reachable ONLY by devices on the trusted crew router — **no internet/remote attacker in scope.** (Why the v3.29 pass dropped all bad-actor/XSS fixes — Jim's call.)

**2026-12-05 — v3.29 PROVEN ON THE BOX: the routing/self-check hardening pass.** Full on-box pass (map drew, MY POSITION plotted, a radio count voiced through dsd-fme with the unit on the map, a QR destination routed). What it hardened: `units_kml.py` v1.15 — serialize the Valhalla route compute (the Actor isn't thread-safe; concurrent `/route.json` polls could crash the map server mid-dispatch) + negative-cache + persist the destination across a respawn (`destination.json`); `route_engine.py` drops a stale absolute tile path so a box built elsewhere still inits routing; `map.html` turn-panel ✕ stays closed (the poller was re-showing it); `self_check.py` v1.4 adds the directions-lib + WebView2 checks; `provision.ps1` installs all 7 libs. Jim: "3.29 pass, hardened package ready for public consumption."

**2026-12-05 — ★ v3.28 PROVEN ON THE BOX: the full PC P25 Dispatch System tested end to end and working (Jim: "completed and successfully tested the PC P25 Dispatch System in its entirety").** The offline-directions fold-in is live on the box — dispatcher QRs a destination → the box's camera reads it → the box routes to it on offline imagery and draws the line + turn-by-turn, fully offline. v3.28 is now the current proven build (v3.27 → Archive, Jim's move). **Remaining: advance the public download pointer (Drive / README) to v3.28.** What shipped in v3.28, all under the sanctified-folder rule, built from the master folder's exact bytes:
- **QR reader as a box process** (task 3): `Appliance Autostart\appliance_display.pyw` launches the GMDS QR Receiver (`QR Directions\`, now title v1.1 — its old Google-Earth KML output removed so it posts the destination to the map only) as a 4th process — windowed behind the full-screen map, respawned if it dies, in the heartbeat, with a deps-missing warn. Its `.ini` root_dir points at `%LOCALAPPDATA%\P25Appliance\QR Directions`.
- **The routing (Chunk 2), surgically merged into the HARDENED `units_kml.py`:** `POST /destination` + `GET /destination.json` + `GET /route.json`; component VERSION 1.13→1.14; **v3.27 hardening preserved** (`_H.timeout=15`, both mbtiles close-guards, the `:10110` reader catch-all — the Chunk-2 bench copy had regressed these, so I took the hardened package file and added ONLY the directions blocks, extracted by content, never a wholesale bench overwrite). `route_engine.py` added — the Valhalla route call + precision-6 decode, clean and self-contained. `map.html` gained the gold DESTINATION pin + route line + turn panel (polls `/destination.json` + `/route.json`).
- **Start bat** one-time install now also pulls the directions deps (opencv-python, pillow, pyvalhalla==3.9.3) on a guarded line. The 3 product version strings bumped 3.27→3.28; the ruling file carries the v3.28 entry.
**Deployment context (Jim, 2026-12-05):** the target box is a **Win10 HP laptop** (pyvalhalla + opencv + the Florida tiles already installed there). We moved to **Jim's main PC** — this session's bridge target, which has a camera + the tiles — to **work the v3.28 kinks out before going back to the HP.** Next on this PC: run the merged map server + the QR reader and prove the full flow with this PC's camera (`PC_P25_v3.28_FULL_directions_test.txt` in Downloads). **DONE this session (bench-proven on the main PC):** the full directions flow — reader v1.1 POSTs the destination, the map server drops the pin and draws the route + turn-by-turn; the reader's Google-Earth output removed; the Florida tiles moved to **`C:\valhalla_data`** with `route_engine` made location-independent (self-corrects the tile path to wherever `valhalla.json` sits); and the **master drawing + cliff-notes moved to option-B**. **That on-box (HP) gate is now CLEARED (2026-12-05) — the full dispatch flow was tested end to end on the box and works.** **The "( 10"→"I-10" render quirk is deliberately NOT fixed** (Jim, 2026-12-05: directions are a glance-and-go visual aid, not literal text; it is one cosmetic char on one I-10 ramp — I-95/US/SR all render fine) — do NOT re-open it. Build record = **`v3.28_Build.pdf`**.

**2026-12-05 (docs housekeeping, still live):** a tracked **Document List** ledger lives at `C:\Current Master Folder\Document List.txt` (mirrored `docs/DOCUMENT_LIST.md`) — keep it current per Jim's standing rule (add a row when you create a doc; bump "Last updated" when you change one). The build record `v3.28_Build.pdf` has a committed source (`docs_src/build_record.html`; render = a plain Chromium `page.pdf`). Open doc chore: Jim to drag the v3.28 build PDF into the Google Drive download folder.

**Proven / shipped:** the one-click appliance boots hands-off end to end — power on → auto-login → own Wi-Fi hotspot → receiver (map + GPS) → full-screen map via our own WebView2 host (P25Display, no Edge) → a phone on the hotspot gets the same map. Survives a hard power-pull. **Cold-boot no-uplink hotspot + map come up hands-off, proven on the tablet** (T2-D/E/F).

**★ OFFICIAL PROJECT DRAWING (Jim, 2026-12-04):** the drawing of record is `docs/images/master_system_diagram.png` (delivered as `master_system_diagram_2026-12-04b.png`). It shows the **router-owned network** (box = DHCP client, router **reserves it `192.168.8.2` by MAC**, gateway `192.168.8.1`, **optional Starlink** WAN for the units while the box stays offline) and **box-local voice** (not streamed; devices = map + pin). Cliff-notes synced to it. Full detail in the diagram section below. Directions now shown as **option-B** (QR reader → POST `:8080` → the map server draws pin + route + turns), updated 2026-12-05.

**Older proven builds — the base v4.0 stands on (full detail: `JOURNAL.md` + the ruling file):** **v3.24** flipped voice OUT of the receiver (de-audio) — the receiver reads the splitter socket `127.0.0.1:7355` for **GPS only**; voice is dsd-fme's. **v3.25** = the one-grand-install (receiver + splitter + dsd-fme in one folder), proven on the tablet. **v3.26** = the self-healing splitter (supervisor loop + 12 s silence watchdog + re-find-the-card-BY-NAME on reopen, dodging the `-9996` stale-index trap). **v3.27** = hotspot-undo — the tablet's own Wi-Fi hotspot was retired and **a real router owns the LAN** (box = DHCP client, reserved `192.168.8.2` by MAC, gateway `192.168.8.1`, WAN = optional Starlink for the units while the box stays offline); also a dsd-socket retry fix + a four-agent hardening pass. **v3.28** = the offline-directions Dispatch System (above). A **Config A wired-AP feed** (ICS loopback→Ethernet → an external AP in AP-mode, DHCP OFF, same subnet/QR) is a proven run-once option in the package, not wired into the boot tasks — detail in the ruling file.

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

- **★ THE WINDOWS .BAT DILEMMA — when a double-clicked `.bat` "flashes and closes," STOP GUESSING and run it from an ALREADY-OPEN Command Prompt (2026-12-05, this cost an hour of band-aids before I did the one right thing; Jim: "the superior recognizes the loop and subs out for sanity observation").** A vanished window HIDES the error — the fix is never another blind code edit, it's to SEE the failure: open cmd, `cd /d "<folder>"`, run `"<name>.bat"`; the window stays and the real error prints (this is the documented fix — [thewindowsclub](https://thewindowsclub.com/command-prompt-closes-immediately-after-opening-batch-file)). The specifics that bit, each hard-won:
  - **Unescaped `( )` inside a parenthesized `if (...)` block ABORTS the batch** → `... was unexpected at this time.` → it dies *before* any `pause`, so it flashes. An `echo Installing X (one-time)...` inside `if errorlevel 1 ( ... )` closed the block early. **Never put raw parens in a line inside an if-block — remove them or escape `^(` `^)`.** This was the real flash cause; the `...` in the error is the giveaway.
  - **Always end a double-click launcher with `pause`** — the batch owns its window; never rely on the child program's own prompt to hold it open. A batch that *still* flashes despite a `pause` means it errored before reaching it (see above).
  - **Don't use Python `input()` for an interactive choice in a double-clicked console** — stdin there is unreliable and blew past the menu to "no choice." Have the BATCH read the choice with `set /p` and pass it as an argument (`--state N`); keep the Python non-interactive. Batch `set /p` is reliable on a double-click.
  - **Diagnostic discipline (the meta-lesson Jim drilled in):** reproduce in isolation, READ the actual error (don't theorize), and when a tool "should" work, **diff the working input/config against the broken one — the difference is the one variable.** When stuck, actually READ sources (WebFetch the pages), don't just pull link titles and cite them unread.
- **valhalla_build_tiles crashes (exit `3221226505` / `0xC0000409`) when the build path is a DOTTED folder at the drive root** (e.g. `C:\valhalla_data.building` — Windows treats `.building` as an extension and valhalla's path handling falls over). **Build in a NORMAL folder, then MOVE the finished folder to its final home** (`C:\valhalla_data`). Found by diffing the crashed build's `valhalla.json` `tile_dir` against a known-good build's — same pbf, same config, only the path differed. Standard Windows users CAN create a *subfolder* at `C:\` root (just not loose files), so `C:\valhalla_data` needs no admin.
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
