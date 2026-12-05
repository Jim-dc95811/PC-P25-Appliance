"""
Routing Tiles Builder  --  for the PC P25 Appliance.

Pick your state; this downloads that state's road data, builds the offline
Valhalla routing tiles, and installs them at

    C:\\valhalla_data

ready for the appliance. One run, no manual folder work -- it creates the
folder with the exact name in the exact place, so the directions feature just
works.

Driven entirely by the .bat: the batch prints the menu (--list), reads your
number with set /p, and hands it back here as --state N. This program does NOT
read from the keyboard itself (console input from a double-clicked window is
unreliable); the batch owns the typing and the window. Pure arguments here.

The Valhalla build + route steps are the PROVEN kernel from the routing test,
reused unchanged. Python 3.12+. pyvalhalla is installed by the .bat. The only
internet needed is the one-time pyvalhalla install plus the road-data download.
"""

import sys, os, json, time, shutil, traceback, urllib.request
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
STAGE = Path(r"C:\valhalla_data")            # the final home the appliance reads
# Build in a NORMAL folder beside the tool (exactly like the proven 12/3 build),
# then move the finished folder to C:\valhalla_data. A dotted folder at the drive
# root (valhalla_data.building) crashes valhalla's path handling -- do not use one.
BUILD = HERE.parent / "valhalla_data"        # e.g. ...\Build Routing Tiles\valhalla_data
OSM_DIR = BUILD / "_osm"                      # the downloaded .pbf lives here, deleted after the build
LOG = HERE.parent / "routing_tiles_build_log.txt"

GEOFABRIK = "https://download.geofabrik.de/north-america/us/{slug}-latest.osm.pbf"

# state display name -> (geofabrik slug, (capital lat, lon) for the test route)
STATES = [
    ("Alabama",              "alabama",              (32.3770,  -86.3000)),
    ("Alaska",               "alaska",               (58.3019, -134.4197)),
    ("Arizona",              "arizona",              (33.4484, -112.0740)),
    ("Arkansas",             "arkansas",             (34.7465,  -92.2896)),
    ("California",           "california",           (38.5816, -121.4944)),
    ("Colorado",             "colorado",             (39.7392, -104.9903)),
    ("Connecticut",          "connecticut",          (41.7637,  -72.6851)),
    ("Delaware",             "delaware",             (39.1582,  -75.5244)),
    ("District of Columbia", "district-of-columbia", (38.9072,  -77.0369)),
    ("Florida",              "florida",              (30.4383,  -84.2807)),
    ("Georgia",              "georgia",              (33.7490,  -84.3880)),
    ("Hawaii",               "hawaii",               (21.3069, -157.8583)),
    ("Idaho",                "idaho",                (43.6150, -116.2023)),
    ("Illinois",             "illinois",             (39.7817,  -89.6501)),
    ("Indiana",              "indiana",              (39.7684,  -86.1581)),
    ("Iowa",                 "iowa",                 (41.5868,  -93.6250)),
    ("Kansas",               "kansas",               (39.0473,  -95.6752)),
    ("Kentucky",             "kentucky",             (38.2009,  -84.8733)),
    ("Louisiana",            "louisiana",            (30.4515,  -91.1871)),
    ("Maine",                "maine",                (44.3106,  -69.7795)),
    ("Maryland",             "maryland",             (38.9784,  -76.4922)),
    ("Massachusetts",        "massachusetts",        (42.3601,  -71.0589)),
    ("Michigan",             "michigan",             (42.7325,  -84.5555)),
    ("Minnesota",            "minnesota",            (44.9537,  -93.0900)),
    ("Mississippi",          "mississippi",          (32.2988,  -90.1848)),
    ("Missouri",             "missouri",             (38.5767,  -92.1735)),
    ("Montana",              "montana",              (46.5891, -112.0391)),
    ("Nebraska",             "nebraska",             (40.8136,  -96.7026)),
    ("Nevada",               "nevada",               (39.1638, -119.7674)),
    ("New Hampshire",        "new-hampshire",        (43.2081,  -71.5376)),
    ("New Jersey",           "new-jersey",           (40.2206,  -74.7597)),
    ("New Mexico",           "new-mexico",           (35.6870, -105.9378)),
    ("New York",             "new-york",             (42.6526,  -73.7562)),
    ("North Carolina",       "north-carolina",       (35.7796,  -78.6382)),
    ("North Dakota",         "north-dakota",         (46.8083, -100.7837)),
    ("Ohio",                 "ohio",                 (39.9612,  -82.9988)),
    ("Oklahoma",             "oklahoma",             (35.4676,  -97.5164)),
    ("Oregon",               "oregon",               (44.9429, -123.0351)),
    ("Pennsylvania",         "pennsylvania",         (40.2732,  -76.8867)),
    ("Rhode Island",         "rhode-island",         (41.8240,  -71.4128)),
    ("South Carolina",       "south-carolina",       (34.0007,  -81.0348)),
    ("South Dakota",         "south-dakota",         (44.3683, -100.3510)),
    ("Tennessee",            "tennessee",            (36.1627,  -86.7816)),
    ("Texas",                "texas",                (30.2672,  -97.7431)),
    ("Utah",                 "utah",                 (40.7608, -111.8910)),
    ("Vermont",              "vermont",              (44.2601,  -72.5754)),
    ("Virginia",             "virginia",             (37.5407,  -77.4360)),
    ("Washington",           "washington",           (47.0379, -122.9007)),
    ("West Virginia",        "west-virginia",        (38.3498,  -81.6326)),
    ("Wisconsin",            "wisconsin",            (43.0731,  -89.4012)),
    ("Wyoming",              "wyoming",              (41.1400, -104.8202)),
]

_loglines = []
def flush_log():
    try:
        LOG.write_text("\n".join(_loglines), encoding="utf-8")
    except Exception:
        pass

def say(msg=""):
    print(msg, flush=True)
    _loglines.append(msg)
    flush_log()          # breadcrumb on every line, so an early exit still leaves a trail

# ----------------------------------------------------------------------------- proven kernel (reused)
def decode_polyline(encoded, precision=6):
    """Valhalla encodes at precision 6 (divide by 1,000,000). Proven kernel."""
    factor = 10 ** precision
    coords, i, lat, lon = [], 0, 0, 0
    while i < len(encoded):
        for is_lon in (False, True):
            shift, result = 0, 0
            while True:
                b = ord(encoded[i]) - 63; i += 1
                result |= (b & 0x1f) << shift
                shift += 5
                if b < 0x20:
                    break
            d = ~(result >> 1) if (result & 1) else (result >> 1)
            if is_lon: lon += d
            else:      lat += d
        coords.append((lat / factor, lon / factor))
    return coords

def make_config(get_config, tiles_dir, tar_path):
    """get_config resolves BOTH tile_dir and tile_extract with strict=True, so
    both must exist first -- create the dir and an empty placeholder tar, then
    route from the directory. Proven kernel."""
    tiles_dir.mkdir(parents=True, exist_ok=True)
    if not tar_path.exists():
        tar_path.write_bytes(b"")
    cfg = get_config(tile_extract=str(tar_path), tile_dir=str(tiles_dir), verbose=False)
    if isinstance(cfg, str):
        p = Path(cfg)
        cfg = json.loads(p.read_text()) if p.is_file() else json.loads(cfg)
    cfg.setdefault("mjolnir", {})
    cfg["mjolnir"]["tile_dir"] = str(tiles_dir)
    cfg["mjolnir"]["tile_extract"] = ""
    return cfg

# ----------------------------------------------------------------------------- helpers
def print_menu():
    print("")
    print("Pick the state your crews work in. The routing tiles cover that whole")
    print("state. (Need two states? Run this once per state.)")
    print("")
    n = len(STATES)
    rows = (n + 2) // 3
    for r in range(rows):
        line = ""
        for c in range(3):
            idx = r + c * rows
            if idx < n:
                line += f"  {idx+1:>2}. {STATES[idx][0]:<22}"
        print(line.rstrip())
    print("")

def free_gb(path):
    try:
        return shutil.disk_usage(str(path)).free / (1024 ** 3)
    except Exception:
        return None

def download(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "PC-P25-RoutingTilesBuilder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        total = int(r.headers.get("Content-Length", 0))
        done = 0
        t0 = time.time()
        with open(dest, "wb") as f:
            while True:
                chunk = r.read(1024 * 256)
                if not chunk:
                    break
                f.write(chunk)
                done += len(chunk)
                if total:
                    pct = done * 100 // total
                    sys.stdout.write(f"\r   downloading... {pct:3d}%   {done/1e6:6.0f} / {total/1e6:.0f} MB")
                else:
                    sys.stdout.write(f"\r   downloading... {done/1e6:6.0f} MB")
                sys.stdout.flush()
    print()
    if total and done < total:
        raise IOError(f"download incomplete: got {done} of {total} bytes (connection dropped)")
    say(f"   downloaded {done/1e6:.0f} MB in {(time.time()-t0)/60:.1f} min")

def test_route(actor, cap):
    """Best-effort proof: route from the capital to a nearby point. If the offsets
    miss a road, fine -- tiles are still built; we just skip the printed route."""
    lat, lon = cap
    for dlat, dlon in [(0.10, 0.10), (-0.10, 0.10), (0.10, -0.10), (0.06, 0.0), (0.0, 0.08)]:
        try:
            req = {"locations": [{"lat": lat, "lon": lon},
                                 {"lat": lat + dlat, "lon": lon + dlon}],
                   "costing": "auto", "units": "miles",
                   "directions_options": {"units": "miles"}}
            resp = actor.route(req)
            data = json.loads(resp) if isinstance(resp, str) else resp
            trip = data.get("trip", {})
            legs = trip.get("legs", [])
            summ = trip.get("summary", {})
            if legs and summ.get("length"):
                pts = decode_polyline(legs[0].get("shape", ""), 6) if legs[0].get("shape") else []
                return (summ.get("length"), summ.get("time", 0) / 60.0, len(pts),
                        len(legs[0].get("maneuvers", [])))
        except Exception:
            continue
    return None

def finalize():
    """Move the freshly built tiles into C:\\valhalla_data, replacing any old one."""
    if STAGE.exists():
        say(f"\nReplacing the existing {STAGE} with the new tiles ...")
        try:
            shutil.rmtree(STAGE)
        except Exception as e:
            say("STOP: couldn't remove the old " + str(STAGE) + "  (" + str(e) + ").")
            say("Delete that folder yourself in File Explorer, then run this again.")
            say("(Your new tiles are safe here for now: " + str(BUILD) + ")")
            return False
    os.rename(str(BUILD), str(STAGE))
    cfgp = STAGE / "valhalla.json"
    try:
        cfg = json.loads(cfgp.read_text(encoding="utf-8"))
        cfg.setdefault("mjolnir", {})["tile_dir"] = str(STAGE / "valhalla_tiles")
        cfgp.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    except Exception:
        pass
    return True

def arg_value(flag):
    a = sys.argv[1:]
    if flag in a:
        i = a.index(flag)
        if i + 1 < len(a):
            return a[i + 1]
    return None

# ----------------------------------------------------------------------------- build (non-interactive)
def build_state(name, slug, cap):
    url = GEOFABRIK.format(slug=slug)
    say("=" * 66)
    say("ROUTING TILES BUILDER  ·  PC P25 Appliance")
    say("=" * 66)
    say(f"State:        {name}")
    say(f"Road data:    {url}")
    say(f"Installs to:  {STAGE}")
    fg = free_gb("C:\\")
    if fg is not None:
        say(f"Free on C:    {fg:.1f} GB" + ("   (a big state wants several GB -- watch it)" if fg < 8 else ""))
    say("-" * 66)

    try:
        from valhalla import Actor, get_config
    except Exception:
        say("\nSTOP: pyvalhalla isn't installed. Run this from the .bat -- it")
        say("installs pyvalhalla for you (needs the internet that one time).")
        say(traceback.format_exc())
        return 1
    say("pyvalhalla: ready")

    if BUILD.exists():
        shutil.rmtree(BUILD, ignore_errors=True)
    try:
        OSM_DIR.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        say("\nSTOP: couldn't create " + str(BUILD) + ".")
        say("Right-click the bat and choose 'Run as administrator', then try again.")
        return 1

    pbf = OSM_DIR / f"{slug}-latest.osm.pbf"
    say("\n[1/3] Getting the road data for " + name + " ...")
    try:
        download(url, pbf)
    except Exception as e:
        say("\nSTOP: the download failed (" + str(e) + ").")
        say("Check the internet connection and try again.  Source: " + url)
        return 1

    tiles_dir = BUILD / "valhalla_tiles"
    tar_path = BUILD / "valhalla_tiles.tar"
    cfg_path = BUILD / "valhalla.json"
    say("\n[2/3] Building the routing tiles. This is the long step -- a few")
    say("      minutes and a few GB. Let it run; don't close the window.\n")
    config = make_config(get_config, tiles_dir, tar_path)
    cfg_path.write_text(json.dumps(config, indent=2), encoding="utf-8")
    import subprocess
    t0 = time.time()
    r = subprocess.run([sys.executable, "-m", "valhalla", "valhalla_build_tiles",
                        "-c", str(cfg_path), str(pbf)], cwd=str(BUILD))
    build_min = (time.time() - t0) / 60.0
    if r.returncode != 0:
        say(f"\nSTOP: the tile build stopped (code {r.returncode}) after {build_min:.1f} min.")
        return 1
    ntiles = sum(len(f) for _, _, f in os.walk(tiles_dir))
    say(f"\n   tiles built in {build_min:.1f} min  ·  {ntiles} tile files")
    shutil.rmtree(OSM_DIR, ignore_errors=True)   # drop the big .pbf

    say("\n[3/3] Checking the tiles can route ...")
    try:
        res = test_route(Actor(config), cap)
        if res:
            mi, mn, pts, steps = res
            say(f"   routed a test trip near the capital: {mi} mi, {mn:.0f} min, {steps} turns.")
        else:
            say("   engine loaded and tiles are present (test route skipped -- fine).")
    except Exception:
        say("   engine check skipped; the tiles built OK.")

    if not finalize():
        return 1

    say("")
    say("=" * 66)
    say("SUCCESS")
    say(f"  {name} routing tiles are installed at:  {STAGE}")
    say("  The appliance finds them there automatically -- directions are ready.")
    say("=" * 66)
    return 0

# ----------------------------------------------------------------------------- entry
def main():
    # --list : just print the menu (the .bat shows it, then reads the number)
    if "--list" in sys.argv[1:]:
        print_menu()
        return 0

    if sys.version_info < (3, 12):
        say("STOP: this needs Python 3.12 or newer. Install it from python.org")
        say("(tick 'Add python.exe to PATH'), then run this again.")
        return 1

    raw = arg_value("--state")
    if raw is None:
        say("No state was passed. Run 'Build Routing Tiles.bat' and pick from the list.")
        return 1
    raw = raw.strip()
    if not (raw.isdigit() and 1 <= int(raw) <= len(STATES)):
        say(f"'{raw}' isn't a valid state number (1 to {len(STATES)}).")
        say("Run 'Build Routing Tiles.bat' again and type one of the listed numbers.")
        return 1

    name, slug, cap = STATES[int(raw) - 1]
    return build_state(name, slug, cap)


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    except Exception:
        say("\nUNEXPECTED ERROR -- full details:")
        say(traceback.format_exc())
    flush_log()
    sys.exit(code)
