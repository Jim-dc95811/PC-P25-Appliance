# Repurposing an old Windows 10 box into an appliance — the reset traps

*Field guide for anyone turning a surplus Windows 10 laptop into a PC P25 (or any) appliance.
Before you can set up a fresh, frozen box you have to get it to a clean Windows first — and the
built-in **Reset this PC** fails on a lot of older machines. Here's why, and the ladder out.
Hand this to your AI helper and work it together.*

---

## The symptom

You go to wipe the box clean — **Settings → Recovery → Reset this PC** — and it fails with:

> **"There was a problem resetting your PC. No changes were made."**

…and/or, if you pick **Cloud download**:

> **"Couldn't download. / Unable to download — reset locally instead."**

This is one of the most common Windows failures on aging hardware. You are not alone, and it
is usually **fixable without new hardware**.

---

## Why it aborts (the mechanism — understand this first)

**Reset this PC does not install Windows from scratch like a DVD.** It **rebuilds your Windows
from the parts already on the disk** — the *component store* (`C:\Windows\WinSxS`), Windows' own
"parts bin." (Cloud download is the same, except it fetches a brand-new parts bin from Microsoft
first.)

Before and during the rebuild it **verifies those parts are intact.** If a part it needs is
corrupt or won't verify, it **refuses to assemble a broken OS on top of your working one and
rolls the whole thing back** — that is the "no changes were made" safe-fail. It would rather
abort clean than hand you a half-built, broken Windows.

So a reset failure almost always means **the source material is corrupt, or the machinery that
applies it is** — *not* that your PC is dead.

---

## Reading the clues

| What you see | What it means |
|---|---|
| **Local reset** fails ("no changes made") | Corrupt component store / system files, **or** a broken recovery environment (WinRE). |
| **Cloud download** *also* fails | The image isn't the problem (cloud supplied a fresh one). It's the **assembly machinery or the store it stages into** — or the disk. |
| Resets fail at **different percentages**, or the PC crashes/freezes/corrupts on its own | Suspect a **failing drive**. Stop and check the disk before wiping. |
| The box **boots and runs fine**, just won't reset | Drive is probably healthy; it's the **reset machinery** (component store / WinRE). The good case. |

---

## The ladder out (run in order, stop when the reset works)

All commands go in an **Administrator** terminal (right-click Start → *Terminal (Admin)* or
*PowerShell (Admin)*).

**1. Check the recovery environment (WinRE).**
```
reagentc /info
```
- Status **Disabled**, or a blank/odd location → that's likely the whole problem. Turn it on:
  ```
  reagentc /enable
  ```
  then retry the reset.
- Status **Enabled** with a real location (e.g. `...\partition5\Recovery\WindowsRE`) → WinRE is
  fine; move on. (It's not the culprit.)

**2. Repair the parts bin (the component store).** This reaches out to Microsoft and pulls
*known-good replacement parts* (needs internet). It crawls — it often **sits a long while around
20 % and again near 62–65 %**. That's normal, not a hang; let it finish (5–20 min).
```
DISM /Online /Cleanup-Image /RestoreHealth
```
- **"The restore operation completed successfully"** → good, continue to step 3.
- Error **`0x800f081f`** ("source files could not be found") → the local repair source is also
  damaged. Don't keep fighting it — jump to the **USB clean install** below (it carries its own
  good source).

**3. Repair the protected system files** (from the now-healthy store):
```
sfc /scannow
```
Then **retry the reset** — with a healthy parts bin it should now go through.

**4. If it still won't, check the disk** (and rule out a dying drive):
```
chkdsk C: /f /r
```
(accept the scheduled check at the next restart). Also check drive health:
```
Get-PhysicalDisk | Select FriendlyName, MediaType, HealthStatus, OperationalStatus
wmic diskdrive get Model,Status
```
`HealthStatus` anything but **Healthy**, or `Status` anything but **OK** → the **drive is
failing**. Back up, replace the drive, *then* reinstall. A reinstall on a dying disk only delays
the next failure.

---

## The guaranteed bypass: USB clean install (the proven path)

When both resets fail and the repairs don't take, **stop using the built-in reset.** Make a
bootable Windows 10 USB and install from it. **Rufus** is the proven tool — it even fetches the
official Microsoft ISO for you; Microsoft's **Media Creation Tool** is the alternative.

**Build the stick (on any working PC):**

1. Get **Rufus** (portable, from rufus.ie) and an **8 GB+ USB stick** — it gets wiped, so move
   anything off it first. (A 128 GB stick is fine; overkill is harmless.)
2. Open Rufus → **Device** = your stick. Beside **Boot selection**, click the **▼ → DOWNLOAD**
   → **Windows 10 → 22H2 → your language → x64 → Download** (pulls the genuine Microsoft ISO),
   or **SELECT** an ISO you already have.
3. **Match the partition scheme to the TARGET machine's firmware — the one setting that matters.**
   On the target box: `Win+R → msinfo32 → "BIOS Mode"`:
   - **UEFI** (almost every box from ~2013 on) → **Partition scheme GPT**, **Target UEFI (non CSM)**.
   - **Legacy** (genuinely old) → **Partition scheme MBR**, **Target BIOS (or UEFI-CSM)**.
   Rufus auto-flips to GPT/UEFI the moment a Win10 ISO loads — correct for modern hardware; only
   change it for a legacy box. (File system auto-sets to **NTFS** because Windows' `install.wim`
   is >4 GB — leave it. If a legacy box's boot menu can't see a GPT/UEFI stick, it's a 2-minute
   re-flash to MBR.)
4. Click **START**. Two dialogs are normal, not errors:
   - **"Revoked UEFI bootloader detected" → OK.** Rufus is flagging that the ISO's boot manager
     is on Microsoft's Secure Boot revocation list (the CVE-2023-24932 / "BlackLotus" fix) —
     **not malware, the ISO is genuine and fine.** In practice it still boots normally on **most**
     machines: that revocation only blocks a bootloader on a box whose Secure Boot block-list
     (**DBX**) has actually been **updated** with it (a deliberate mitigation most old refurb
     machines never had applied). IF a particular target *does* reject it (a **"Security
     Violation"** at first boot), it's a 30-s fix — temporarily turn **Secure Boot OFF** in the
     target's BIOS, install, then turn it back on.
   - **"Windows User Experience" (Customize installation?).** For an appliance, tick
     **Create a local account** (name it, e.g. `p25`) **and Disable data collection (Skip
     privacy questions)** → **OK.** This bakes in a clean **local admin** and skips the whole
     Microsoft-account OOBE push — exactly the no-MS-account / no-PIN box the appliance wants
     (and it designs out the SMB/sign-in gremlin). Leave the boxes unticked for a stock OOBE.
5. Wait for the Status bar to read **DONE** (green).

**Install from it:**

6. Boot the problem box from the USB (boot-menu key, commonly **F9**, or **Esc** for the startup
   menu, on HP).
7. **Install now** → when asked for a key, click **"I don't have a product key"** → pick the
   **same edition** the box shipped with (Home vs Pro) → **delete the old Windows partitions** →
   install.

Why this always works: **USB setup runs its own installation environment**, so it bypasses the
broken WinRE and the corrupt on-disk store entirely. Bonus for an appliance: you get a
**bloat-free, factory-clean base** — better than a manufacturer reset, which reinstalls the
OEM junk.

---

## Your Windows license is safe (don't fear the wipe)

Since Windows 10, activation is a **digital license tied to the machine's hardware** — it lives
in the **UEFI firmware** (embedded OEM key) and on **Microsoft's activation servers**, matched
to the hardware. **It is not stored on the hard drive, so wiping the drive cannot erase it.**

A clean reinstall re-activates **automatically** as long as:
1. You install the **same edition** (Home→Home / Pro→Pro), and
2. It's the **same hardware** (not a new motherboard).

You never type a key — click **"I don't have a product key"** during setup, finish, connect to
the internet, and it flips to *activated* on its own.

**Belt-and-suspenders — record this before you wipe** (admin PowerShell):
```
(Get-CimInstance SoftwareLicensingService).OA3xOriginalProductKey   # firmware OEM key
winver                                                              # note Home vs Pro
```
Optional strongest insurance: sign the box into a Microsoft account once so the license is
*linked to the account* too (then "I changed hardware" recovery is available). For a frozen
offline appliance you'll finish on a **local** account anyway — the link is optional, not needed
for same-hardware reactivation.

---

## Then: the appliance setup

Once you're on a clean Windows 10, follow the fresh-box deployment order (OOBE offline → local
admin → do all internet-once installs → reboot/prove → **freeze**, no more Windows updates). The
whole point: the box goes offline and stays frozen, so the usual "unsupported Windows 10 is
risky" problem is designed out — the risk needs a network the box never has.

**Garmin USB GPS? Install its driver in that same online window.** A Garmin USB GPS (e.g. the
GPS 18 USB) speaks Garmin's own binary protocol through Garmin's driver, which a bare Windows 10
does **not** have (and the setup script installs Python libraries, not Windows drivers). Plugged
in while online, Windows Update usually fetches it on its own; if not, install Garmin's official
**USB Drivers** package once:
`https://www8.garmin.com/support/download_details.jsp?id=591` (file `USBDrivers_2312.exe`). That
2015 installer needs **.NET Framework 3.5**, which a fresh Windows 10 doesn't include — Windows
offers to fetch it on demand the first time you run the installer, so let it (a Microsoft
component, and you're already online; one more reason this belongs in the online window).
Confirm the GPS then appears in Device Manager under **Garmin Devices** — not as a COM port, and not as an
Unknown device — and that the box's own position actually plots, **before you freeze**. (A plain
serial-NMEA puck needs no driver; Windows sees it as a COM port.) Don't bundle a vendor's
installer in the package — it's the owner's to install from the vendor; link to the official
source instead.
