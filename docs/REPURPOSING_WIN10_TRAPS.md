# Giving an old Windows 10 box a second life as an appliance

*Field guide for turning a surplus Windows 10 laptop or tablet into a PC P25 (or any) appliance
— from picking the right machine off the end-of-life surplus wave, through getting it to a
clean Windows (the built-in **Reset** fails on a lot of older machines), to the brand-by-brand
keys you'll need. Hand this to your AI helper and work it together.*

**Why now:** Windows 10 reached end of support, so capable business laptops and tablets are
flooding the resale market cheap. A frozen, offline, single-purpose appliance is their ideal
second life: **the very thing that makes an unpatched Windows 10 risky — the open internet — is
designed out**, because the box goes offline and stays frozen. No updates, no cloud, near-zero
cost, and the decode load is light enough for old hardware. One honest number to size against:
the whole P25 decode stack sits around **17 % CPU steady** (the voice decoder is the only real
load), so anything from roughly the last decade is plenty.

---

## 1. What to grab — the surplus wave (rugged preferred)

The machines retiring in bulk right now are **ex-corporate business laptops** (3–6-year-old
fleet leases coming off contract) and **business Windows tablets**. They're built better than
consumer gear, they were maintained, and they're cheap. For a field fire/EMS appliance,
**ruggedized is strongly preferred** — it rides in a truck, lives in heat and vibration, and a
dust-sealed, drop-rated box with a bright sunlight-readable screen is worth more than raw specs.

**The single biggest rugged buying factor: a cheap, available vehicle cradle/dock.** A rugged
box earns its keep bolted into a cab, and the dock is what makes the one-cable install real
(power + the UFO202 + Garmin ride through it). Before you buy a rugged unit, confirm its
**vehicle cradle exists used and cheap** — on the mainstream Toughbook/Getac lines they're
plentiful on the resale market; on an orphan model the dock can cost more than the laptop.
**Pick the model the docks are common for, not the other way around.**

### The usual suspects

**Rugged laptops (field-preferred):**
- **Panasonic Toughbook CF-31 / CF-33 / FZ-55** — the fire/EMS/utility standard. CF-31 (clamshell,
  long battery, everywhere used, docks dirt-cheap); CF-33 (detachable 2-in-1, lighter); FZ-55
  (newer, modern CPUs, still docked widely). Vehicle cradles are the most abundant of any rugged
  line — a strong default.
- **Getac B300 / S410 / V110** — rugged clamshells, bright screens, good dock ecosystem.
- **Dell Latitude Rugged / Rugged Extreme (5420/7220 Rugged, 5430/7330 Rugged)** — rugged bodies
  that still take standard Dell keys and tooling; docks available but check the specific model.
- **Durabook S14I / Z14I** — capable and cheaper, but **confirm the vehicle dock before buying** —
  the smaller ecosystem is exactly where an orphan-dock trap bites.

**Semi-rugged / business laptops (good value, less abuse-tolerant):** a business-grade
**Dell Latitude 5000/7000**, **HP EliteBook 800-series**, or **Lenovo ThinkPad T/L-series** is a
fine non-field or base-station appliance at the lowest price — spill-resistant and sturdy, just
not drop/dust-sealed. Semi-rugged = tougher than consumer, not fully sealed; fully-rugged = IP-rated,
MIL-STD drop, sunlight screen. Match the tier to where the box lives.

**Business tablets:** **Panasonic Toughpad / Toughbook tablets**, **Getac tablets**, **Dell
Latitude Rugged tablets**, or a plain **Microsoft Surface Pro** (not rugged — base-station use).
A tablet with few USB ports needs a powered hub for the UFO202 + Garmin; size that in.

### What to check before you buy a used rugged unit
- **Vehicle dock availability + price** (above) — the #1 factor.
- **Seller's own photos, not stock images** — refusal to show the actual unit is a red flag.
- **BIOS/supervisor password** — the most common support headache on eBay rugged units; a locked
  BIOS **can't be cleared** and blocks changing boot order to install. **Buy from a seller who
  confirms no BIOS password.**
- **Port covers and seals present** (missing covers = replacement cost, and the seal is the point).
- **Screen** — scratches, burn-in, and the **nits rating / anti-glare** (sunlight readability is
  why you bought rugged).
- **Battery** and included charger (rugged chargers are pricey à la carte).
- **Windows 11 note:** native Win11 needs an 8th-gen Intel Core or newer — irrelevant here, we
  run frozen Windows 10 on purpose, so older CPUs are fine.

New rugged runs $3,000–5,000; refurbished starts under $1,000 — the whole reason this path works.

---

## 2. Is this box worth it? — the 60-second triage

Before you invest an afternoon, size the candidate against what the appliance actually needs.

| Check | Minimum | Why |
|---|---|---|
| **CPU** | Anything ~2015+ (Intel 5th-gen Core, or a modern Celeron/Pentium like the N5100) | The decode stack is ~17 % CPU steady; dsd-fme (voice) is the only hog. Headroom is huge; this is almost never the limit. |
| **RAM** | 4 GB floor, **8 GB comfortable** | Windows 10 + Python decode + the map server + the browser display. 8 GB is the sweet spot on surplus gear. |
| **Storage** | **50 GB free**, SSD strongly preferred | The package + Valhalla routing tiles + your offline `.tpkx` maps. An SSD also dodges the "dying drive" reset-failure trap below. |
| **USB ports** | 2 free (or 1 + a powered hub) | The UFO202 sound card **and** the Garmin GPS. A tablet with one port needs a hub — size it in. |
| **Battery** | Holds a charge for the away-from-truck case | A vehicle-docked box runs on truck power; a man-pack needs a real battery. A dead battery is a cheap replace on common models, a dealbreaker on orphans. |
| **Screen** | Readable where it'll live | Sunlight-readable (high-nits, anti-glare) for a cab; any panel for a base station. |

**Fatal signs — walk away or replace the part first:** a drive that fails `chkdsk` / shows
unhealthy SMART (see §4), a locked BIOS password (§1), or cracked seals on a unit you're buying
*for* its ruggedness. Everything else is usually fixable cheap.

---

## 3. Before you wipe — record the license, clear BitLocker, know your brand

Three things to do *before* you touch the disk. Skip them and you can lock yourself out or lose
activation.

### 3a. Your Windows license is safe — but record it anyway
Since Windows 10, activation is a **digital license tied to the machine's hardware**: it lives in
the **UEFI firmware** (embedded OEM key) and on **Microsoft's activation servers**, matched to
the hardware. **It is not on the hard drive, so wiping the drive cannot erase it.** A clean
reinstall re-activates **automatically** as long as you install the **same edition**
(Home→Home / Pro→Pro) on the **same hardware**. You never type a key — during setup click
**"I don't have a product key,"** finish, connect to the internet once, and it flips to
*activated* on its own.

Belt-and-suspenders — record this before you wipe (admin PowerShell):
```
(Get-CimInstance SoftwareLicensingService).OA3xOriginalProductKey   # firmware OEM key
winver                                                              # note Home vs Pro
```

### 3b. BitLocker — the surplus-box lockout trap
A corporate-surplus box very often arrives with **BitLocker drive encryption ON** (fleet IT turns
it on, and Windows turns on *automatic device encryption* by itself on many machines once someone
signs in with a Microsoft or work account). The trap: the moment you change boot order or boot
install media, the box can demand a **48-digit recovery key** you don't have — and it stalls you
cold.

- **Get the key, or decide you don't need it.** You're wiping the disk anyway, so you don't need
  the *data* — but you may need the key to get *past* the recovery prompt to reach setup. Find it:
  - **Personal Microsoft account:** from another device, **aka.ms/myrecoverykey** → sign in →
    match the **first 8 digits of the Key ID** shown on the box's recovery screen.
  - **Work/school account:** **aka.ms/aadrecoverykey** → Devices → the device → View BitLocker Keys
    (you may have to ask that organization's IT — and on an ex-corporate box, the key may live in a
    *former employer's* tenant you can't reach).
  - A **printout** or a **USB text file** saved when BitLocker was first turned on.
- **If you genuinely can't get the key:** you can't *unlock* the volume, but you can still **wipe**
  it — in the clean-install partition step (§5) **delete all partitions** and the encrypted volume
  goes with them. You lose the old data (which you didn't want) and install fresh. The only thing
  BitLocker can truly block is changing settings *inside* the running old Windows; a full
  delete-and-install gets around it.
- **Cleanest, when you still have the running old Windows:** turn BitLocker **off** first
  (Control Panel → BitLocker → Turn off → let it decrypt) so no prompt ever appears.

### 3c. Know your brand
Note the maker and model now and keep §6 open — you'll need that brand's **boot-menu key** to boot
the USB and its **driver tool** after. On a Surface there's no keyboard key at all (§6).

---

## 4. The Reset trap and the repair ladder

Before a fresh, frozen box you have to get it to a clean Windows — and the built-in
**Reset this PC** fails on a lot of older machines. Here's why, and the ladder out. (If you'd
rather skip straight to the guaranteed path, §5 is the USB clean install; it bypasses all of
this. On a box that boots fine, the ladder is worth one pass first — it's faster when it works.)

### The symptom
**Settings → Recovery → Reset this PC** fails with **"There was a problem resetting your PC. No
changes were made,"** and/or, on **Cloud download**, **"Couldn't download."**

### Why it aborts (understand this first)
**Reset does not install Windows from scratch like a DVD.** It **rebuilds Windows from the parts
already on the disk** — the *component store* (`C:\Windows\WinSxS`). Before and during the rebuild
it **verifies those parts are intact**; if one is corrupt it **refuses to assemble a broken OS and
rolls back** — the "no changes were made" safe-fail. So a reset failure almost always means **the
source parts are corrupt, or the machinery that applies them is** — *not* that the PC is dead.

### Reading the clues
| What you see | What it means |
|---|---|
| **Local reset** fails ("no changes made") | Corrupt component store / system files, **or** a broken recovery environment (WinRE). |
| **Cloud download** *also* fails | The image isn't the problem (cloud supplied a fresh one). It's the **assembly machinery or the store it stages into** — or the disk. |
| Resets fail at **different percentages**, or the PC crashes/corrupts on its own | Suspect a **failing drive.** Stop and check the disk before wiping. |
| The box **boots and runs fine**, just won't reset | Drive is probably healthy; it's the **reset machinery.** The good case. |

### The ladder (run in order, stop when the reset works)
All commands go in an **Administrator** terminal (right-click Start → *Terminal (Admin)*).

**1. Check the recovery environment (WinRE).**
```
reagentc /info
```
Status **Disabled** or a blank/odd location → likely the whole problem; turn it on and retry:
```
reagentc /enable
```
Status **Enabled** with a real location (e.g. `...\partition5\Recovery\WindowsRE`) → fine, move on.

**2. Repair the parts bin (component store).** Pulls known-good replacement parts from Microsoft
(needs internet). It crawls — often sits a long while near **20 %** and again near **62–65 %**;
that's normal, let it finish (5–20 min).
```
DISM /Online /Cleanup-Image /RestoreHealth
```
- **"completed successfully"** → continue to step 3.
- Error **`0x800f081f`** ("source files could not be found") → the local repair source is also
  damaged; don't keep fighting — jump to the **USB clean install** (§5).

**3. Repair the protected system files** (from the now-healthy store), then **retry the reset:**
```
sfc /scannow
```

**4. If it still won't, check the disk** (rule out a dying drive):
```
chkdsk C: /f /r
Get-PhysicalDisk | Select FriendlyName, MediaType, HealthStatus, OperationalStatus
wmic diskdrive get Model,Status
```
`HealthStatus` anything but **Healthy**, or `Status` anything but **OK** → the **drive is
failing.** Replace it, *then* reinstall — a reinstall on a dying disk only delays the next failure.

---

## 5. The guaranteed bypass — USB clean install (the proven path)

When resets fail and repairs don't take, **stop using the built-in reset** and install from a
bootable USB. **Rufus** is the proven tool — it even fetches the official Microsoft ISO for you
(Microsoft's **Media Creation Tool** is the alternative). USB setup runs its **own installation
environment**, so it bypasses the broken WinRE and the corrupt on-disk store entirely, and you
get a **bloat-free, factory-clean base** — better than an OEM reset that reinstalls the junk.

**Build the stick (on any working PC):**
1. Get **Rufus** (portable, rufus.ie) and an **8 GB+ USB stick** (it gets wiped — clear it first).
2. Rufus → **Device** = your stick. Beside **Boot selection**, **▼ → DOWNLOAD → Windows 10 → 22H2 →
   language → x64 → Download** (genuine Microsoft ISO), or **SELECT** an ISO you have.
3. **Match the partition scheme to the TARGET's firmware** — the one setting that matters. On the
   target: `Win+R → msinfo32 → "BIOS Mode"`:
   - **UEFI** (almost every box from ~2013 on) → **GPT**, **Target UEFI (non CSM)**.
   - **Legacy** (genuinely old) → **MBR**, **Target BIOS (or UEFI-CSM)**.
   Rufus auto-flips to GPT/UEFI when a Win10 ISO loads — correct for modern hardware; change it
   only for a legacy box. (File system auto-sets to **NTFS** because `install.wim` is >4 GB — leave
   it.)
4. **START.** Two dialogs are normal, not errors:
   - **"Revoked UEFI bootloader detected" → OK.** Rufus is flagging the ISO's boot manager is on
     Microsoft's Secure Boot revocation list (the CVE-2023-24932 / "BlackLotus" fix) — **not
     malware; the ISO is genuine.** It still boots on **most** machines; only a box whose Secure
     Boot block-list (**DBX**) was actually updated rejects it. If a target *does* (a **"Security
     Violation"** at first boot), it's a 30-s fix: turn **Secure Boot OFF** in the target's BIOS,
     install, turn it back on.
   - **"Windows User Experience."** For an appliance, tick **Create a local account** (e.g. `p25`)
     **and Disable data collection** → **OK.** This bakes a clean **local admin** and skips the
     Microsoft-account OOBE push — the no-MS-account / no-PIN box the appliance wants (and it
     designs out the SMB/sign-in gremlin).
5. Wait for **DONE** (green).

**Install from it:**
6. Boot the problem box from the USB — tap its **boot-menu key** (§6) at power-on.
7. **Install now** → when asked for a key, **"I don't have a product key"** → pick the **same
   edition** the box shipped with (Home vs Pro) → **delete the old Windows partitions** (this also
   clears a BitLocker-locked volume, §3b) → install.

---

## 6. Brand quick reference

The key you need most is the **one-time boot-menu key** (to boot the USB) — tap it repeatedly the
instant you power on. The **BIOS/UEFI setup key** is for changing Secure Boot or boot order
permanently. **Universal fallback: the correct key is printed on the maker's splash screen for a
second at power-on** — if a listed key doesn't take, watch the splash, or tap each of F2/F8/F9/
F10/F12/Esc/Del in turn. The **driver tool** is what you run *after* install (§7) to pull that
brand's drivers; the **BitLocker** note is where that brand tends to escrow keys (§3b).

| Brand | Boot-menu key | BIOS/UEFI setup | Secure Boot note | Driver tool (after install) |
|---|---|---|---|---|
| **Dell** (incl. Latitude Rugged) | **F12** | **F2** | In BIOS → Boot/Secure Boot | **Dell Command \| Update** (or SupportAssist) |
| **HP** (EliteBook/ProBook) | **F9** (or **Esc** → startup menu → F9) | **F10** | Esc menu → BIOS → Secure Boot | **HP Image Assistant** (enterprise) / HP Support Assistant |
| **Lenovo ThinkPad** | **F12** (or **Enter** at logo → F12) | **F1** | F1 → Security → Secure Boot | **Lenovo System Update** (ThinkPad/commercial) |
| **Lenovo consumer (IdeaPad)** | **Novo button** (pinhole) or **Fn+F12** | **Novo button** → BIOS Setup, or **F2** | In BIOS | **Lenovo Vantage** |
| **Acer** | **F12** (may need enabling in BIOS first) | **F2** (or **Del**) | F2 → Boot → Secure Boot | Acer Care Center / support site |
| **ASUS** | **Esc** or **F8** | **F2** (or **Del**) | In BIOS → Boot/Security | MyASUS / support site |
| **Toshiba / Dynabook** | **F12** | **F2** | In BIOS | Dynabook/Toshiba support site |
| **MSI** | **F11** | **Del** | In BIOS → Settings → Boot | MSI Center / support site |
| **Samsung** | **Esc** (watch the splash) | **F2** | In BIOS | Samsung Update / support site |
| **Microsoft Surface** | **no key** — shut down, hold **Volume-Down**, press+release **Power**, keep holding Vol-Down until the dots appear | hold **Volume-Up** + press Power | Surface UEFI → Security | Surface support site (driver/firmware pack) |
| **Panasonic Toughbook** | **F2** into Setup → set boot order there (some models support a boot menu — watch the splash) | **F2** | Setup → Security | **Panasonic PC Settings Utility** / Panasonic support |
| **Getac** | **F2** into Setup → set boot order there (watch the splash) | **F2** | Setup → Security | Getac driver download page / Getac Utility |
| **Durabook** | watch the splash (rebadged; **F2**/**F12** vary by model) | **F2** | Setup → Security | Durabook support site |
| **Generic / unknown** | watch the splash; try **F12 → F9 → Esc → F8** | try **F2 → Del** | — | Windows Update + the maker's support site |

**Surface specifics (no keyboard key):** make the USB stick **FAT32, ≥16 GB** (not NTFS — Surface
UEFI wants FAT32 to boot it); disconnect all other USB devices first (the Surface will try to boot
from any of them); in Surface UEFI → **Boot configuration**, enable **Boot from USB devices** and
drag **USB Storage** to the top. If you'd run a Windows Insider build on it before, toggle Secure
Boot off and back on so the stick is recognized.

---

## 7. After the install — drivers, the appliance, then freeze

You're on a clean Windows 10 now. Everything that needs the internet happens in **one online
window**; then the box goes offline and **frozen** forever. Order matters.

1. **OOBE already gave you a local admin** (the Rufus "Create a local account" tick, or at the
   network screen pick **"I don't have internet → Continue with limited setup"**). No Microsoft
   account, no PIN — which also sidesteps the SMB/sign-in gremlins.
2. **Drivers — run the brand's driver tool (§6) while online.** A clean install leaves generic
   drivers; the OEM tool pulls the right network/chipset/GPU/touch drivers. Do this first so the
   network and the sound stack are solid before the appliance goes on.
3. **Appliance internet-once installs:**
   - **Python 3** from python.org, tick **Add to PATH** (winget is often absent on a fresh Win10).
   - Run the **Start bat once** — it pulls the Python libraries (numpy/scipy/pyserial + the
     splitter's sounddevice).
   - **Evergreen WebView2 Runtime** — ⚠ the *silent breaker*: a fresh Win10 may lack it, and the
     full-screen display needs it.
   - **Garmin USB GPS driver** (§8), if you're using a Garmin puck.
   - **Build Routing Tiles → `C:\valhalla_data`** (the per-state download, if you want offline
     turn-by-turn) — this needs the internet too, so it belongs in this window.
4. **Install autostart → reboot → prove** the full-screen appliance (map draws, your position
   plots, a fleet unit appears). Set **auto-login.**
5. **Give the box its airgap network:** `ncpa.cpl` → the Ethernet adapter → IPv4 → **static
   `192.168.137.1`**, mask `255.255.255.0`, **gateway + DNS `192.168.137.233`** (a dead address —
   nothing lives there, so the box has no road to the internet), then **turn the box's Wi-Fi OFF.**
   Point the crew router at LAN `192.168.137.2`, DHCP `192.168.137.3–.7`.
6. **THEN freeze** — disable Windows Update. The box is already walled off by its dead-end gateway
   + Wi-Fi off, so it can serve the LAN but can never reach the internet. That host-enforced airgap
   **is** the offline enforcement — the reason a frozen, unsupported Windows 10 is safe here.

---

## 8. The Garmin USB GPS driver (if you use one)

A Garmin USB GPS (e.g. the **GPS 18x USB**) speaks Garmin's **own binary protocol** through
Garmin's driver, which a bare Windows 10 does **not** have (and the appliance setup installs
Python libraries, not Windows drivers). Install it in the same online window:

- Plugged in while online, **Windows Update usually fetches it on its own.**
- If not, install Garmin's official **USB Drivers** package once:
  `https://www8.garmin.com/support/download_details.jsp?id=591` (file `USBDrivers_2312.exe`).
  That 2015 installer needs **.NET Framework 3.5**, which a fresh Windows 10 doesn't include —
  Windows offers to fetch it on demand the first time you run the installer; **let it** (a
  Microsoft component, you're already online).
- **Confirm it before you freeze:** the GPS should appear in Device Manager under **Garmin
  Devices** — *not* as a COM port, *not* as an Unknown device — and the box's own position should
  actually plot.

**A plain serial-NMEA puck needs no driver** — Windows sees it as a COM port and the appliance
reads it directly. (Watch the one trap: if the box has a *second* NMEA source, like a tablet's
built-in GPS sensor on its own COM port, disable that built-in sensor in Device Manager so the
appliance locks onto the right puck.)

**Don't bundle a vendor's installer in the package** — it's the owner's to install from the
vendor; link to the official source instead.
