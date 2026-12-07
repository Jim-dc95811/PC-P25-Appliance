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
    Last : 2026-12-07 (v4.1 DOC AUDIT + FINALIZATION -- whole package-doc set
           reconciled + re-rendered to v4.1; then AI Map Guide added to the package
           (Drive + master folder), the Install Guide + Build-with-AI stale v4.0
           download links repointed to the v4.1 Drive folder 1i77tGVv; public page
           links repointed. See the v4.1 block in Version Revision Notes.txt.)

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

- Build It With Your AI - P25 Appliance v4.1.pdf
    What : the "hand this to your AI and build the box together" guide, now
           APPLIANCE-specific (dedicated box, splitter + dsd-fme, router-owned
           LAN, the v4.0 map buttons). The old "...P25 Receiver v2.6.pdf" was the
           FLAGSHIP product's guide (wrong Drive/GitHub links, browser-voice) that
           had been copied into the appliance package -- REPLACED, not bumped.
    Lives: package root + Downloads/Drive download
    Ver  : v4.1 (2026-12-07)  ·  Source: [committed] docs_src/appliance_build_guide.html
           (render: render_str.py page.pdf, house style)
    Last : 2026-12-07 (renamed v4.0 -> v4.1; the stale v4.0 Drive-folder download
           link repointed to the v4.1 folder 1i77tGVv; PDF re-rendered into the
           master v4.1 folder, 225,436 B).  Earlier 2026-12-06 (blind-audit
           hardening: package-download step added, Move 2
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
    What : the IT/security deployment review (components, 4 deps, 3 LAN ports,
           zero outbound, ranked risks).
    Lives: package root  ·  Ver: v2.6-era
    Source: [none committed]  (CLAUDE.md references docs_src/security_review.html
            -- NOT in the repo; rebuild if edited)
    Last : 2026-11-30 era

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

- The AI Map Guide - ArcGIS Earth Unlocked.pdf
    What : the ArcGIS Earth Unlocked family's "make your maps with your AI"
           guide -- the map-sourcing companion that walks an AI through building
           the .tpkx maps this appliance reads (the box ships with no maps). A
           COPY of the family doc, free to diverge from the family original.
    Lives: package root (added 2026-12-07) + Google Drive v4.1 folder
           (copy id 1RbFpvoEOLINP_8NB30zfWagL8yKv8N9r). The public appliance
           page's "AI map guide" link points at that Drive copy.
    Ver  : version-agnostic (2026-11-27 content)  ·  Source: [none committed]
           (the editable source lives in the ArcGIS-Earth-Unlocked family repo,
           NOT here; content reviewed correct + current 2026-12-07)
    Last : 2026-12-07 (copied into the v4.1 package per Jim; content verified)

================================================================================
C. REPO DOCS  (in GitHub, not shipped in the package)
================================================================================

- docs/HARDENING_PLAN.md
    What : the hardening work list (tiers T1..T4, what's done/open).
    Lives: repo docs/  ·  Source: [self]

- docs/REPURPOSING_WIN10_TRAPS.md
    What : the Win10-refurb traps field guide (Reset-fails ladder, Rufus clean
           install, Garmin driver, freeze). The markdown sibling of the public
           "Repurposing Windows 10..." PDF (section E below).
    Lives: repo docs/  ·  Source: [self]
    Last : 2026-12-04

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
    Lives: package root (ships in the v4.1 folder) + Google Drive v4.1 folder
           1i77tGVvjxLpBbRU92MZ_0RHUhX1iBtuT (PDF id 10WmItoXAJpId-uwmgHkWciDf4jDahdn0)
    Ver  : v4.1 (2026-12-07)  .  Source: [committed] docs_src/install_guide.html
           (render: docs_src/render_str.py with abs paths -> Playwright page.pdf;
            images in docs_src/install_img/: ip_before/ip_after/autostart_result.png
            + router_lan_mock.png (a hand-made brand-free router-admin LAN-IP mock,
            source docs_src/router_lan_mock.html, rendered #card via scratchpad/render_el.py))
    Last : 2026-12-07 (the Part-1 download link, which still pointed at the OLD
           v4.0 Drive folder, repointed to the v4.1 folder 1i77tGVv; PDF re-rendered
           into the master v4.1 folder, 1,784,433 B).  Earlier 2026-12-06 (draft
           Parts 1-4 + TWO blind-audit passes + the critical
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

- Repurposing Windows 10 devices for PC P25 Appliance Use.pdf
    What : the ~10-page public field guide for giving an old Win10 laptop a
           second life as a frozen offline appliance. Version-agnostic (no
           version number; no tonight-changes needed). Markdown sibling =
           docs/REPURPOSING_WIN10_TRAPS.md (section C).
    Lives: Jim's Downloads + Google Drive (shared download folder)
    Ver  : 2026-12-04  ·  Source: [none committed] (styled HTML not in repo)
    Last : 2026-12-04  ·  Note: current -- no changes needed from the v3.27 work.

- (cross-repo) PC-P25-Receiver public site + download guides
    What : the public GitHub-Pages site + Build/User guides for the FLAGSHIP
           receiver product. These live in the SIBLING repo
           PC-P25-Receiver-and-GPS-Map-Plotter, tracked there, not here.
    Note : listed only as a pointer so this ledger is complete.

================================================================================
2026-12-07 -- v4.1 DOC AUDIT  (whole package reconciled + bumped to v4.1)
================================================================================
Context: v4.1 went OFFICIAL (box proven end-to-end). The package-doc set was
reconciled against the Google Drive snapshot (Jim: newest/best), then every
doc carrying a v4.0 label was re-rendered to v4.1. The v4.1 FOLDER is now the
complete Drive download (Jim re-uploads it + hands over new links).

RE-RENDERED to v4.1 (source verified to reproduce the Drive PDF first):
  - Claude McNally P25 Receiver User Guide.pdf      src user_guide_v4.html
  - Claude McNally P25 Receiver - Install Guide.pdf src install_guide.html
      (incl. the hard-typed C:\...v4.0 extract path x10 -> v4.1)
  - Wizard Eyes Only.pdf (System Technical Ref)     src system_technical_reference.html
  - Build It With Your AI - P25 Appliance v4.1.pdf  src appliance_build_guide.html  (RENAMED v4.0->v4.1)
  - PC_P25_v4.1_Dependency_Manifest.pdf             src dependency_manifest.html    (RENAMED)
  - v4.1_Build.pdf                                  src build_record.html           (RENAMED; + new v4.1 section)
  - Hardware & Setup Reference.pdf                  src hardware_setup_reference.html   [now committed]
  - Software & Security Assessment.pdf              src security_review.html            [now committed]
      (genuine 'Before 4.0'/'pre-4.0' history preserved)
  - Audio_Capture_Engineering_Reference.pdf         src audio_capture_reference.html [now committed]
      (v2.6 -> v4.1 + NEW section 5.5: the v4.1 WASAPI boot-resolver fix)

SOURCE NOTE: hardware_setup_reference.html, security_review.html, and
audio_capture_reference.html now HAVE committed sources in docs_src/ (the last
two vendored from the sibling PC-P25-Receiver repo). Flip their SOURCE flags to
[committed] in section B next pass.

TRANSFERRED as-is from Drive (version-agnostic or no label change):
  - Running It as an Appliance.pdf (no version ref)
  - Repurposing Windows 10 devices....pdf (version-agnostic)
  - Our Decoder vs dsd-fme - the Voice Clarity Gap.pdf  (v3.23 = genuine history)
  - Dispatch QR Broadcaster v7.html ; master_system_diagram_2026-12-05_optionB.png
  - Remove P25 Autostart.bat (Jim: stays in)

FLAG -- NO SOURCE: 'How It Works - the Signal Path.pdf' carries a stale v3.25
label and has no committed source in docs_src. Shipped as-is (its content is
version-agnostic). Rebuild a source the next time it is edited, then bump it.

JIM DELETES (bridge can't): the 3 old v4.0-named PDFs now superseded by their
v4.1 twins -- 'Build It With Your AI - P25 Appliance v4.0.pdf',
'PC_P25_v4.0_Dependency_Manifest.pdf', 'v4.0_Build.pdf'. (Already removed by Jim:
the stale v2.6 Build guide, Config A - Ethernet AP setup.pdf, and User Guide.md.)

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
