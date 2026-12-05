"""
route_engine.py  -  offline turn-by-turn via Valhalla, for the map server.

The route call and the precision-6 polyline decode are the PROVEN kernel from the
standalone Valhalla routing test, reused verbatim. Everything else is clean
plumbing: find the config/tiles, load the Actor once, and hand back a simple
{coords, steps, miles, minutes} dict the map page can draw.

Fully optional: if pyvalhalla is not installed, or no valhalla.json / tiles are
found, RouteEngine.available stays False and route() returns None -- the map
server runs exactly as before, just with no route drawn. Nothing here touches the
internet; the tiles are read locally.
"""
import json, os
from pathlib import Path


def decode_polyline(encoded, precision=6):
    """Valhalla encodes the road line at precision 6 (divide by 1,000,000), NOT
    Google's 100,000. (Proven kernel -- do not change the factor.)"""
    factor = 10 ** precision
    coords, i, lat, lon = [], 0, 0, 0
    n = len(encoded)
    while i < n:
        for is_lon in (False, True):
            shift, result = 0, 0
            while True:
                b = ord(encoded[i]) - 63
                i += 1
                result |= (b & 0x1f) << shift
                shift += 5
                if b < 0x20:
                    break
            d = ~(result >> 1) if (result & 1) else (result >> 1)
            if is_lon:
                lon += d
            else:
                lat += d
        coords.append([lat / factor, lon / factor])
    return coords


class RouteEngine:
    def __init__(self, config_path=None):
        self.available = False
        self.config_path = ""
        self._actor = None
        self._err = ""
        cfg = self._find_config(config_path)
        if not cfg:
            self._err = "no valhalla.json found (built by the Valhalla routing test)"
            return
        try:
            from valhalla import Actor
            config = json.loads(Path(cfg).read_text(encoding="utf-8"))
            # The tiles sit beside valhalla.json, so point the engine there and
            # ignore any stale absolute tile_dir baked in at build time -- the
            # folder then works at ANY location (C:\valhalla_data, package, etc.).
            config.setdefault("mjolnir", {})["tile_dir"] = str(Path(cfg).parent / "valhalla_tiles")
            # also drop any stale absolute tile_extract (the 0-byte build .tar) so a
            # box built elsewhere doesn't fail Actor init and silently lose routing.
            config["mjolnir"].pop("tile_extract", None)
            self._actor = Actor(config)
            self.available = True
            self.config_path = cfg
        except ImportError:
            self._err = "pyvalhalla not installed (the .bat installs it)"
        except Exception as e:
            self._err = f"valhalla load failed: {e}"

    def _find_config(self, config_path):
        """Look where the standalone test put valhalla.json, plus a couple of
        sensible spots and a ROUTE_CONFIG env override. First hit wins."""
        cands = []
        if config_path:
            cands.append(Path(config_path))
        env = os.environ.get("ROUTE_CONFIG")
        if env:
            cands.append(Path(env))
        here = Path(__file__).resolve().parent
        cands += [
            Path(r"C:\valhalla_data") / "valhalla.json",   # the box's tiles live here
            here / "valhalla_data" / "valhalla.json",
            here.parent / "valhalla_data" / "valhalla.json",
            Path.home() / "Downloads" / "Valhalla Routing Test" / "valhalla_data" / "valhalla.json",
        ]
        for c in cands:
            try:
                if c and c.is_file():
                    return str(c)
            except OSError:
                pass
        return None

    def route(self, frm, to):
        """frm, to = (lat, lon). Returns {coords, steps, miles, minutes} or None.
        coords = [[lat,lon], ...] for the drawn line; steps = [{text, miles}, ...]."""
        if not self.available:
            return None
        req = {
            "locations": [{"lat": frm[0], "lon": frm[1]},
                          {"lat": to[0], "lon": to[1]}],
            "costing": "auto",
            "units": "miles",
            "directions_options": {"units": "miles"},
        }
        try:
            resp = self._actor.route(req)
        except Exception:
            return None
        try:
            data = json.loads(resp) if isinstance(resp, str) else resp
            trip = data.get("trip", {})
            legs = trip.get("legs", [])
            if not legs:
                return None
            summ = trip.get("summary", {})
            shape = legs[0].get("shape", "")
            coords = decode_polyline(shape, 6) if shape else []
            steps = [{"text": m.get("instruction", ""),
                      "miles": round(float(m.get("length", 0)), 1)}
                     for m in legs[0].get("maneuvers", [])]
            return {
                "coords": coords,
                "miles": round(float(summ.get("length", 0)), 1),
                "minutes": int(round(float(summ.get("time", 0)) / 60.0)),
                "steps": steps,
            }
        except Exception:
            return None
