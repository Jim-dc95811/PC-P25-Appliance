================================================================================
PC P25 APPLIANCE  --  DOCUMENT LIST  (the deliverable-doc ledger)
================================================================================

WHY THIS FILE EXISTS
--------------------
Jim's standing instruction (2026-12-05): "keep a document list and track these,
don't create them and forget them." Over this project we have produced many
PDFs, guides and diagrams. They were getting made, handed over, and then LOST --
no record of where each one lives, what version it is, or (the painful one)
where its editable SOURCE is. So a later session re-reads a stale PDF, or has to
REBUILD a doc from scratch because the source vanished into a dead scratchpad.

This ledger ends that. Every deliverable doc is listed here with: what it is,
where the file lives, its version/date, where its SOURCE is (so it can be
edited, not rebuilt), and when it was last updated.

THE RULE (read before touching any doc)
---------------------------------------
1. When you CREATE a doc, add a row here in the same session. No orphans.
2. When you UPDATE a doc, bump its "Last updated" here and, if it ships in the
   package, follow the sanctified-folder version rule (see Version Revision
   Notes.txt) -- the doc rides inside the version folder.
3. SOURCE is the most important column. If a doc has no committed source, it
   CANNOT be edited later, only rebuilt from the rendered PDF -- flag it so the
   next session knows to recreate the source the next time it touches that doc.
4. "Package" docs live inside the current version folder and are copied forward
   with every version clone. "Repo" docs live in the GitHub repo. "Downloads/
   Drive" docs are narrative/public hand-outs, not shipped in the package.
5. Keep the authoritative copy of THIS file in C:\Current Master Folder (next to
   Version Revision Notes.txt); mirror it to the repo at docs/DOCUMENT_LIST.md.

Legend for SOURCE:  [committed] = editable source in the repo  ·
                    [none]      = no source; rebuild from the PDF if edited  ·
                    [self]      = the file IS its own source (markdown/txt)

================================================================================
A. RULING / CONTINUITY  (not shipped; govern the project)
================================================================================

- Version Revision Notes.txt
    What : THE ruling file. Full version history + the standing sanctified-
           folder rule. Authoritative; wins over any other prose.
    Lives: C:\Current Master Folder\Version Revision Notes.txt
    Ver  : tracks the project (CURRENT VERSION line at top)  ·  Source: [self]
    Last : 2026-12-05 (v4.0 BUILT; v3.28 + v3.29 PROVEN on the box)

- Document List.txt  (this file)
    What : the deliverable-doc ledger.
    Lives: C:\Current Master Folder\Document List.txt  (+ repo docs/DOCUMENT_LIST.md)
    Ver  : living  ·  Source: [self]
    Last : 2026-12-06 (Install Guide marked COMPLETE + live on Drive;
           master <-> repo re-synced via the bridge this session.)

- CLAUDE.md
    What : AI continuity + the resume protocol + THE DELIVERY GATE + landmines.
    Lives: repo root (/home/claude/pc-p25-appliance/CLAUDE.md)
    Ver  : living  ·  Source: [self]
    Last : 2026-12-06 (Install Guide flipped to DONE + on Drive; PDF-re-render
           status narrowed; v4.0; delivery gate)

- JOURNAL.md
    What : dated build history (reference, not required reading).
    Lives: repo root  ·  Ver: living  ·  Source: [self]
    Last : see file

- README.md
    What : repo front page.
    Lives: repo root  ·  Ver: living  ·  Source: [self]

================================================================================
B. PACKAGE DOCS  (ship inside the current version folder under C:\Current Master
   Folder\ ; copied forward with every version clone)
================================================================================

- Claude McNally P25 Receiver User Manual (User Guide) .pdf
    What : the end-user OPERATING manual (how to run the receiver + map day to
           day). 25 pp, 20 sections in 4 parts. Distinct from the Install Guide
           (which is setup-only).
    Lives: package root (.pdf) + delivered to Jim's Downloads as
           "Claude McNally P25 Receiver User Manual v4.0.pdf"
    Ver  : v4.0  ·  Source: [committed] docs_src/user_guide_v4.html
           (render: docs_src/render_str.py with ABS paths -> Playwright page.pdf;
            images in docs_src/user_manual_img/ -- 12 REAL live-box screenshots +
            signal_path_diagram.jpeg + red_alert_bar.png, referenced by relative
            path so Playwright loads them. Rendered PDF is a gitignored artifact.)
    Last : 2026-12-06 (REWORKED from the prior 18-pp draft -> 25 pp. Every mock
           screenshot replaced with Jim's real live-box shots; §18 "Every button"
           became ONE SECTION PER BUTTON (Blank/Follow/Maps/Phone/Alias/Camera/
           Clear/Min), each with its own shot; added the real 6-window boot
           (1 splitter + 4 dsd + map), the status-strip health dot, the decode
           proof ($GNGGA+$PP25,9076803), the voice/splitter windows, the dispatch
           camera->PIN DROPPED->route flow, and tightened §7 to the asymmetric
           .137 model. All facts code-verified (map.html, units_kml.py,
           appliance_display.pyw), not from notes. THEN two cold blind auditors
           (form/layout + content/operability) -- no blockers -- folded: button
           entries made atomic (keep-together), window count made consistent
           (6 total / 5 minimized), voice-volume how-to, dispatch-needs-phone-
           online, stale threshold ~90 s, pick-a-map vs auto-discovery, GMDS
           window named, P25 defined up front, shutdown note, Clear-for-any-
           viewer. Master-folder PACKAGE fold-in (shipping the new PDF inside the
           version folder) is Jim's freeze/bump call.)
    Last : 2026-12-06 (later) -- FULL re-audit of all 20 sections against the LIVE
           master-folder v4.0 code (map.html, units_kml.py, traveler_pc.py,
           combo_core.py, appliance_display.pyw, splitter.py, GMDS reader) + Jim's
           real screenshots. One substantive correction: the NAC was wrongly shown
           as a MAP top-strip feature -- the voice-free appliance emits no
           $PLKT,NAC, map.html leaves that field blank, and the NAC is a dsd-WINDOW
           reading (Call Info "455"). Fixed in 5 places. Everything else verified
           true (signal path, 6-window boot, 90s stale, GPS binary/serial+fix>=1,
           maps scan/no-default, .137 network, Camera->/camera flag->GMDS window,
           all 8 buttons, every GMDS on-screen string, alarms SOUND CARD/GPS LOST).
           Corrected PDF re-rendered + in Jim's Downloads; Jim updated it
           version-wise on the Google Drive. Master-folder fold-in still his call.)
    Last : 2026-12-06 (later) -- §14 EXPANDED to convey the whole dispatch tool
           chain in order (Jim: "google maps - clipboard - broadcaster - teams -
           phone - appliance - remote users", starting at the clipboard): rewrote
           §14 as Links 1-5 with Jim's real screenshots (dispatch_gmaps_copy.png =
           right-click Google Maps -> copy coordinate; dispatch_broadcaster.png =
           the v6 Broadcaster w/ the Sender field) + the Broadcaster's Sender
           default ("Dispatch", never "Unknown Sender") + a NEW "pre-printed cards
           for common destinations" no-Teams shortcut (make the QR once, print it,
           keep it in the vehicle, scan it like a phone screen) + an EXAMPLE CARD
           SHEET figure (dispatch_sample_cards.png: 4 sample cards w/ real QRs,
           generated with the Broadcaster's encoder -- illustrative per Jim, "just
           showing humans pics"). Now 28 pp. Delivered to Downloads as
           "...v4.0 (dispatch + cards).pdf". NOTE (separate, flagged to Jim): the
           from-scratch QR encoder has a narrow edge case -- a few payload lengths
           don't single-shot cv2-decode (box reader uses cv2 but is multi-frame +
           contrast-variant, so likely fine live); worth a bench check, not fixed.)
    Last : 2026-12-06 (latest) -- §14 Link 2 UPDATED for Broadcaster v7: Address
           field removed, one Sender field default "-" (never "Unknown Sender");
           figure swapped to the v7 screenshot (dispatch_broadcaster_v7.png). PDF
           re-rendered (4,571,787 B) -> Downloads; Jim updated it on Drive as
           "Claude McNally P25 Receiver User Guide.pdf". The QR-encoder single-shot
           quirk above is now PARKED by Jim (seen 54/58/66 chars; the short "-"
           default sidesteps it; box reader is multi-frame). Dispatch-side + docs
           only; box v4.0 pristine.

- Build It With Your AI - P25 Appliance v4.0.pdf
    What : the "hand this to your AI and build the box together" guide, now
           APPLIANCE-specific (dedicated box, splitter + dsd-fme, router-owned
           LAN, the v4.0 map buttons). The old "...P25 Receiver v2.6.pdf" was the
           FLAGSHIP product's guide (wrong Drive/GitHub links, browser-voice) that
           had been copied into the appliance package -- REPLACED, not bumped.
    Lives: package root + Downloads/Drive download
    Ver  : v4.0 (2026-12-06)  ·  Source: [committed] docs_src/appliance_build_guide.html
           (render: render_str.py page.pdf, house style)
    Last : 2026-12-06 (blind-audit hardening: package-download step added, Move 2
           two-pass/offline-forever fix, autostart file-picker + auto-login method,
           SOUND CARD LOST note, router/Wi-Fi/WU methods; .137 network; opening
           Win10-wipe gate -> the new AI repurposing companion below)
    FLAG : Jim to DELETE the old "Build It With Your AI - P25 Receiver v2.6.pdf"
           from the download folder (the bridge can't delete).

- Repurpose an Old Win10 PC - With Your AI.pdf
    What : the AI-companion version of the Win10 refurbish/wipe field guide --
           hand-it-to-your-AI voice, one command at a time (reset-fails ladder,
           Rufus USB clean-install bypass, baked local admin, license-safe,
           Garmin driver). The human/technician PDF ("Repurposing Windows 10
           devices...", section E) stays as the DIY real-deal; this is its AI twin.
           It IS the target of the Build guide's opening Win10-wipe gate (Move 0).
    Lives: Downloads + Google Drive (same download folder as the package)
    Ver  : v1.0 (2026-12-06)  ·  Source: [committed] docs_src/repurpose_win10_with_ai.html
           (render: render_str.py page.pdf, house style; content from
           docs/REPURPOSING_WIN10_TRAPS.md)
    Last : 2026-12-06 (created this session, Jim's ask)
    FLAG : Jim to drag it into the Google Drive download folder beside the package.

- Hardware & Setup Reference.pdf
    What : hardware wiring + setup reference (UFO202, Garmin, hub).
    Lives: package root  ·  Ver: v2.6-era  ·  Source: [none committed]
    Last : 2026-11-30 era

- Software & Security Assessment.pdf
    What : the IT/security deployment review (every component, 7 PyPI deps, the
           LAN ports 8080/10110 + loopback 7355/8099, zero outbound, ranked risks).
    Lives: package root  ·  Ver: v4.0
    Source: [committed] docs_src/security_review.html  (render: render_str.py
            with ABS paths; rendered PDF is a gitignored artifact)
    Last : 2026-12-06 -- AUDITED against the live v4.0 package + CORRECTED. The
           doc had claimed the pre-4.0 voice files "do not exist in 4.0"; they DO
           still ship (imbe_decode/imbe_tables/voice_frames/voice_ws + imbe_ota.exe
           + voice_build/) -- v4.0 is kept pristine (Jim: harmless, not worth a
           4.1), so the DOC was fixed to disclose them as present-but-inert dead
           code (new risk R8 + §3.2 rewrite + §3 folder inventory incl. Exclusive
           Test / UFO202 Audio Probe). Also added the appliance's loopback :8099
           single-instance lock to §6. THEN a 2nd pass: a cold spawned agent
           audited it against the System Technical Reference (49pp). Added fixes:
           POST /camera is an UNAUTHENTICATED LAN write (any device can enable the
           box camera) -> §8 + R1 + §3.3; pyvalhalla IS pinned ==3.9.3 (only 1 of 7)
           -> fixed R5/§4 "no pinning"; R3 = Garmin's OWN driver (not Windows'),
           online-once install -> §4/§5; added settings.json to stored-files;
           named the GMDS reader. (Broadcaster NOT a box component -- separate
           dispatch-side tool in its own Drive folder; correctly omitted.)
           Corrected 9-pp PDF -> Jim's Downloads as "Software & Security Assessment
           (v4.0 corrected).pdf" (package copy left untouched -- pristine 4.0;
           Jim's call to swap in / update on Drive).

- Running It as an Appliance.pdf
    What : appliance-hardening doctrine + concrete Windows steps.
    Lives: package root  ·  Ver: v2.6-era
    Source: [none committed]  (CLAUDE.md references docs_src/appliance_
            hardening.html -- NOT in the repo; rebuild if edited)
    Last : 2026-11-30 era

- Config A - Ethernet AP setup.pdf
    What : the wired-AP (Config A) wiring + AP-mode setup sheet.
    Lives: package root  ·  Ver: v3.26-era  ·  Source: [none committed]
    Last : 2026-12-01

================================================================================
C. REPO DOCS  (in GitHub, not shipped in the package)
================================================================================

- docs/HARDENING_PLAN.md
    What : the hardening work list (tiers T1..T4, what's done/open).
    Lives: repo docs/  ·  Source: [self]

- docs/REPURPOSING_WIN10_TRAPS.md
    What : the Win10-refurb field guide, now a full 8-section cross-market guide
           (what-to-grab/rugged + vehicle cradles, triage, before-you-wipe
           license/BitLocker, Reset-fails ladder, Rufus clean install, per-brand
           boot/BIOS/driver table, online-window->freeze, Garmin). Canonical
           content; the styled PDF renders from docs_src/repurpose_win10_guide.html.
    Lives: repo docs/  ·  Source: [self]
    Last : 2026-12-07

- docs/The Appliance Build - Concept and Roadmap.pdf
    What : the appliance concept + feature roadmap (living design doc).
    Lives: repo docs/
    Source: [committed] docs_src/appliance_roadmap.html  (render = Chromium
            print of the HTML)
    Last : 2026-11-29 era

- docs/images/master_system_diagram.png   -- THE OFFICIAL PROJECT DRAWING
    What : the whole machine on one page (router-owned LAN, box-local voice).
           Mirrored in CLAUDE.md's permanent cliff-notes block -- change BOTH
           together and re-render.
    Lives: repo docs/images/
    Source: [committed] docs_src/master_system_diagram.html
            render = docs_src/render_master.py (Playwright, #card screenshot @2x)
    Last : 2026-12-05 (router-owned network + directions option-B -- both drawn;
           drawing matches the CLAUDE.md cliff-notes)

- Dispatch QR Broadcaster manual + diagram
    What : the dispatch-side manual + its flow diagram (directions feature).
    Lives: source only, repo docs_src/
    Source: [committed] docs_src/dispatch_manual.html, docs_src/manual_diagram.html
            + manual_diagram.png
    Last : 2026-12-06 (latest) -- filename ref bumped v6 -> "Dispatch QR
           Broadcaster v7.html" (v7 = Address removed, one Sender field default
           "-"). Matching bump in dispatch/README.md.

================================================================================
D. BUILD RECORD  (narrative hand-out; Downloads + Google Drive)
================================================================================

- v4.0_Build.pdf   (title inside: "Offline Driving Directions -- Build Record")
    What : the narrative build record. Its body is the directions Dispatch
           System (Valhalla routing, the 5-stage chain, Option B, Win10 deploy,
           landmines); the version-standing + status now read v3.28 PROVEN,
           v3.29 PROVEN, and a v4.0 section (the six-item field-UX pass).
    Lives: Jim's Downloads + Google Drive
    Ver  : v4.0 (2026-12-05)  ·  Source: [committed] docs_src/build_record.html
    Last : 2026-12-05 (re-rendered to v4.0_Build.pdf: v3.28 + v3.29 proven on
           the box; added the v4.0 field-UX-pass section. Supersedes
           v3.28_Build.pdf / v3.27_Build.pdf.)
    FLAG : Jim to re-drop v4.0_Build.pdf into the Google Drive download folder;
           the old v3.28_Build.pdf is superseded.

- PC_P25_v4.0_Dependency_Manifest.pdf
    What : the complete "everything the box needs to run" component list, built
           from the code: Python, the 7 pip libs, WebView2, the Garmin driver,
           the bundled programs (dsd-fme, P25Display), the copy-by-USB data
           (Valhalla tiles, maps), grouped by provenance. v4.0 added NO new
           dependencies, so the list is unchanged from v3.28/v3.29.
    Lives: Jim's Downloads  (candidate to ship in the package + Drive)
    Ver  : v4.0  ·  Source: [committed] docs_src/dependency_manifest.html
           (render: plain Chromium page.pdf, 2 pp, house style)
    Last : 2026-12-05 (re-rendered to v4.0; added the "no new deps" note.
           Supersedes PC_P25_v3.28_Dependency_Manifest.pdf.)

- System_Technical_Reference.pdf
    What : THE full reproduction blueprint (the "mother of all" reference) -- the
           whole system derived to the metal for a from-scratch rebuild: radio
           physics + C4FM, the decode engine (FULL DSP: frontend/fsk4_demod/
           framer/bch_nid/pdu_blocks), GPS (Garmin D800 + serial), the map server
           (.tpkx bundle format, alarms), voice (dsd-fme integration + a rebuild-
           it-yourself appendix), dispatch + offline directions, the appliance OS
           layer, the laws, a coder-to-coder 'Py Script' jam (incl. the .bat files),
           and full constants / wire-protocol / landmines appendices. 42 pp.
    Lives: Jim's Downloads; on Google Drive as "Wizard Eyes Only" (Drive
           label only -- the PDF opens with its real 'System Technical
           Reference' title, as built: the insiders' joke, a solid read for the rest)
    Ver  : 2026-12-06  .  Source: [committed] docs_src/system_technical_reference.html
           (render: docs_src/render_str.py -- Playwright Chromium page.pdf, house style)
    Last : 2026-12-06 (created, then THREE independent blind fresh-eyes audits + three fix passes.
           The GPS decode kernel is now rebuildable bit-exact from the page alone, no numpy needed:
           Appendix B reproduces the fsk4 MMSE taps 129x8, the C4FM matched-filter taps (91), _DEINT,
           GFexp/GFlog, voice iW/iX/iY/iZ, AND the full BCH(63,16) decoder (bchDec + nid_codeword).
           MMSE/Viterbi exactness pinned (init state, imu clamp, history order, next-state, tail,
           block-count); voice framing + speaker-ID given, vocoder honestly = mbelib (ships in the
           package); P25 + glossary. Then (2026-12-06) added the directions PREREQUISITE -- the box
           must carry a Valhalla tile folder at C:\valhalla_data (valhalla.json + valhalla_tiles/);
           without it route_engine silently stays off (pin shows, no route line). 49 pp. Only
           genuinely un-rebuildable-from-page: the mbelib IMBE audio, by design.)

- Claude McNally P25 Receiver - Install Guide.pdf
    What : the COMMON-MAN install guide -- plain "do this, see that" steps from
           "download the folder off Google Drive" to a working box, then the
           optional network (Part 4: wall the box off with a static-IP dead-end
           gateway + set up the router to serve other devices). Install-ONLY;
           day-to-day use is the separate User Guide. Uses Jim's two IP screenshots
           + the cropped autostart-result shot. 13 pp.
    Lives: Jim's Downloads + Google Drive (LIVE -- Drive folder
           1aKmmkvgdi39wM4HU4iPOOrBPWfAig0Gu, PDF id 1-9wT3fk5iqc7UJCKe_WNLjwP-j6LiyVZ,
           verified present)  ·  candidate to also ship in the package on a version bump
    Ver  : v4.0 (2026-12-06)  .  Source: [committed] docs_src/install_guide.html
           (render: docs_src/render_str.py with abs paths -> Playwright page.pdf;
            images in docs_src/install_img/: ip_before/ip_after/autostart_result.png
            + router_lan_mock.png (a hand-made brand-free router-admin LAN-IP mock,
            source docs_src/router_lan_mock.html, rendered #card via scratchpad/render_el.py))
    Last : 2026-12-06 (draft Parts 1-4 + TWO blind-audit passes + the critical
           Build-Routing-Tiles step. Part 3 now builds the directions tiles to
           C:\valhalla_data (per-state, online-once) -- an INSTALL step, not a use-
           feature; without it route_engine draws no route. Fill-ins FILLED (Drive
           1aKmmkvgdi39wM4HU4iPOOrBPWfAig0Gu, Garmin agree.jsp?id=4071, 50 GB).
           CORRECTED 2026-12-06 from Jim's REAL select-all download (zip inspected):
           the link lands INSIDE the folder; the user selects all + hits the download
           arrow, producing a "drive-download-<ts>.zip" whose contents are LOOSE at the
           top level (Appliance Autostart/, System Files/, Start ....bat, the PDFs) with
           NO wrapping folder. So Part 2 now extracts into a NAMED folder: type
           C:\Claude McNally P25 Receiver v4.0 in the Extract-All box (NOT just C:\), so
           the loose contents land inside it and every downstream path holds. Earlier
           "zip wraps a folder / type C:\" note was the FOLDER-download method, not this
           one. Screenshot install_img/drive_download.png added to Part 1.
           2026-12-06 (later): migrated
           to the OFFICIAL .137 static network scheme (box static 192.168.137.1 /
           dead-gw .233 / Wi-Fi off; router .137.2 / DHCP .3-.7) -- PROVEN LIVE by
           Jim on the router + PC. Part 4A router section no longer "thin": added a
           generic brand-free LAN-IP mock (router_lan_mock.png) since crews may use
           ANY router model, and de-branded the GL.iNet-specific text (factory addr
           -> "on the router's label"). THIRD blind low-skill-user audit folded
           2026-12-06: do-everything-on-ONE-PC banner (Part 1), two-outcome rewrite of
           the Start-bat "run twice" steps 7-8, extract-into-NAMED-folder fix (real
           select-all zip is loose-at-top, name drive-download-*), named GL LAN menu
           path, firewall "allow all" note. CORRECTED the download method to Jim's real
           select-all + drive_download.png. COMPLETE end-to-end + ILLUSTRATED: Jim's
           live working shots placed -> map_working.png (step 10 payoff: MY POSITION +
           fleet unit live) + phone_qr_working.png (Part 4: Phone QR @ .137.1). Full
           arc download->extract->installs->autostart console->reboot->live map->phone.
           Disk figure CONFIRMED: 50 GB free (Jim, 2026-12-06) -- checklist is correct.
           WebView2 page a judgment call. Earlier
           pass-1 detail: SmartScreen
           "More info -> Run anyway" at the .bat steps; real airgap (Part 4B now
           turns the box Wi-Fi OFF, not just a dead-end Ethernet gateway); Part 4
           reordered router-first so the Ethernet adapter is live when its static
           IP is set; extract-from-Downloads-to-C:\ (no loose-zip-to-root admin
           wall); one-button python.org/downloads/ URL; USB plug-in step; honest
           "windows open, full-screen after autostart" map wording; solo-box
           "disconnect now" fix. The three fill-ins are FILLED: Drive folder
           1aKmmkvgdi39wM4HU4iPOOrBPWfAig0Gu, Garmin driver
           www8.garmin.com/support/agree.jsp?id=4071, 50 GB disk.
           NETWORK uses the NEW static .137 scheme, NOT the old .8.2 -- do not
           "correct" it back.
           ==> RESOLVED/CLOSED 2026-12-06: the Drive-zip extract behavior WAS
           verified from Jim's real select-all zip (loose contents, named-folder
           extract in Part 2) and the manual Start-bat run WAS verified against the
           real .bat (control window + services, "close THIS window", NOT the
           full-screen map -- that's the orchestrator at boot). The guide is now
           COMPLETE + ILLUSTRATED + LIVE ON GOOGLE DRIVE. The only remaining
           (optional) item is a package-ship: folding this PDF into the master
           version folder on a freeze/bump -- Jim's call, since it's already the
           Drive download.)

================================================================================
E. PUBLIC HAND-OUTS  (cross-repo; live on the PC-P25-Receiver public site/Drive)
================================================================================

- Repurposing Windows 10 - Field Guide.pdf  (styled; 13 pp)
    What : the public field guide for giving an old Win10 laptop/tablet a second
           life as a frozen offline appliance -- now the full 8-section build
           (surplus wave + rugged/vehicle-cradle, triage, license/BitLocker,
           Reset ladder, Rufus, per-brand table, freeze, Garmin). Version-agnostic.
           Content sibling = docs/REPURPOSING_WIN10_TRAPS.md.
    Lives: Jim's Downloads (sent 2026-12-07) -> Google Drive (Jim drags in);
           supersedes the older 10-pp "...for PC P25 Appliance Use.pdf".
    Ver  : 2026-12-07  ·  Source: [committed] docs_src/repurpose_win10_guide.html
           (render = docs_src/render_str.py <html> <pdf>, house style, Letter)
    Last : 2026-12-07  ·  Note: rendered PDF is a gitignored build artifact.

- (cross-repo) PC-P25-Receiver public site + download guides
    What : the public GitHub-Pages site + Build/User guides for the FLAGSHIP
           receiver product. These live in the SIBLING repo
           PC-P25-Receiver-and-GPS-Map-Plotter, tracked there, not here.
    Note : listed only as a pointer so this ledger is complete.

================================================================================
MAINTENANCE REMINDERS  (open doc chores, oldest first)
================================================================================
- [DONE 2026-12-06] User Manual reworked to v4.0: all buttons documented (one
  section each, incl. Clear/Min/Camera), stale-linger + drop-a-stale covered,
  real screenshots, two blind audits folded. Open only: Jim's freeze/bump to
  ship the new PDF inside the master version folder (it's already in Downloads).
- v4.0 Drive-download redo (2026-12-05): the Downloads copy now carries the v4.0
  Dependency Manifest + Build Record + the new appliance Build-It-With-Your-AI,
  and both the Manifest + Build Record were also added to the master package.
  JIM still deletes, in the Downloads folder, before dragging up: the old
  "Build It With Your AI - P25 Receiver v2.6.pdf", the "Exclusive Test" folder,
  and "System Files\__pycache__".
- Several package PDFs (Audio Capture, Hardware, Security, Appliance, Config A)
  have NO committed source. Next time any one is edited, recreate its source in
  docs_src/ and change its SOURCE flag here to [committed].
================================================================================
