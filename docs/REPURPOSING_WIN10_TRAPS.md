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

## The guaranteed bypass: USB clean install

When both resets fail and the repairs don't take, **stop using the built-in reset.** Make a
bootable Windows 10 USB and install from it:

1. On any working PC, download Microsoft's **Media Creation Tool** → create Windows 10 install
   media on an 8 GB+ USB stick.
2. Boot the problem box from the USB (boot-menu key, commonly **F9 / F12 / Esc** on HP).
3. Choose **Install now** → when asked for a key, click **"I don't have a product key"** →
   pick the **same edition** the box shipped with (Home vs Pro) → delete the old Windows
   partitions → install.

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
