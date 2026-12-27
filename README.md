# PC-P25-Appliance — v4.1

**The PC P25 Appliance is a free Windows software package that decodes supported P25 Tier 1 GPS location information from received C4FM radio signals, parses the coordinates, and plots each reporting radio by its unit ID on a live map, while playing supported clear voice communications.**

It uses a two-way radio receiver, a USB sound card, and an optional GPS receiver for your own position. A camera reads destination QR codes so the software can plot the destination and display on-screen turn-by-turn directions.

After initial setup and preparation of offline map and routing data, the software operates independently on the PC's own screen. You supply the computer and hardware. A router or gateway is not required for the receive-only appliance; live-map sharing to a trusted local network is optional.

**Time freezing:** provision the dedicated PC, verify the job works, then permanently disconnect it from the internet. Leave Windows Update and background services unchanged, and correct the clock locally as needed. The installation guide's Part 4 is an optional local-map-sharing configuration, not a dependency of the appliance.

[Public project website](https://jim-dc95811.github.io/PC-P25-Receiver-and-GPS-Map-Plotter/)

[Download v4.1](https://drive.google.com/drive/folders/1i77tGVvjxLpBbRU92MZ_0RHUhX1iBtuT) · [Install guide](https://drive.google.com/file/d/10WmItoXAJpId-uwmgHkWciDf4jDahdn0/view) · [User manual](https://drive.google.com/file/d/162lGy3_iZaTMnKjSdu1eMp_i3KUt7zlg/view) · [Build it with your AI](https://drive.google.com/file/d/13uBwvV0Ds-bt8_hS183CzToJMeHxJM3K/view)

[Build record](https://drive.google.com/file/d/1elu6NCTQ0hYClYY1wT_zFpssd-v-g6ih/view) · [Dependency manifest](https://drive.google.com/file/d/1J0KgKHc839-raoLiqnP1cw3mzN2vAAVE/view) · [System technical reference](https://drive.google.com/file/d/1_doOiFAYEVHGxzr42rMr_Vrt-wb7cwrl/view) · [Software and security assessment](https://drive.google.com/file/d/10uGl7P2blYvAk7_xRv28sT5Tj7M2f7f1/view)

![PC P25 Appliance system overview](docs/images/master_system_diagram.png)

## Current release: v4.1

The PC P25 Appliance builds on the original PC P25 Receiver & GPS Map Plotter. It combines a live map for compatible P25 radios that transmit supported location data, voice for supported authorized clear traffic, the operator's optional GPS position, and offline driving directions. Connected crew devices can open the map on a trusted local network; the voice plays on the appliance itself.

The dedicated appliance automatically starts its display and receiver when powered on. The current v4.1 package includes the existing appliance setup layer, the dispatch QR broadcaster and the routing-tiles builder. Use the **v4.1 installation guide** above as the current setup authority rather than older engineering instructions.

- v4.1 was field-tested on the dedicated appliance on December 7, 2026. The [build record](https://drive.google.com/file/d/1elu6NCTQ0hYClYY1wT_zFpssd-v-g6ih/view) describes the confirmed boot/capture and first-run installation fixes and earlier field results.
- Initial setup and preparation of routing data require internet access; properly provisioned daily operation is offline. Maps and applicable routing data are separate, and need to cover the intended area.
- The appliance is intended for authorized monitoring, standalone or with optional map sharing on a trusted isolated local network. Internet isolation reduces exposure but does not eliminate LAN, removable-media or other risks. The map is not a substitute for approved dispatch, navigation or safety procedures.
- The original [PC P25 Receiver & GPS Map Plotter repository](https://github.com/Jim-dc95811/PC-P25-Receiver-and-GPS-Map-Plotter) remains the public homepage and an archive of earlier lite-receiver development. Earlier packages are not the current v4.1 appliance download.

## Repository layout

- `receiver/` — receiver, map, voice and directions source.
- `appliance/` — dedicated-box startup and appliance layer.
- `dispatch/` — standalone dispatch QR broadcaster and documentation.
- `Build Routing Tiles/` — existing routing-data preparation tool; also included in the v4.1 Drive folder.
- `docs/` and `docs_src/` — engineering reference material and document sources.

## Offline maps

The receiver reads supported `.tpkx` and `.mbtiles` offline imagery. [ArcGIS Earth Unlocked](https://jim-dc95811.github.io/ArcGIS-Earth-Unlocked/) contains the companion map-making tools. The [AI map guide](https://drive.google.com/file/d/1RbFpvoEOLINP_8NB30zfWagL8yKv8N9r/view) explains the map workflow.

## Status and feedback

The current release is v4.1. The documented field test is not a certification of every radio, PC, deployment or network; check the intended setup and maps locally. For questions or field observations, use [project issues](https://github.com/Jim-dc95811/PC-P25-Appliance/issues).

*Claude McNally's PC P25 Receiver & GPS Map Plotter — receive-only. The appliance does not transmit on or alter a radio. The source license is in [LICENSE](LICENSE); third-party components retain their own terms.*
