"""
qr_decode.py — sealed QR decode kernel for the Directions Capture companion.

This is the proven decode engine lifted, bit-faithful, from Jim's GMDS QR Receiver
(v1.0.1 Gold Hotfix): the bright-screen decode ladder and the coordinate/MacroDroid
parsing. It is adopted here as a sealed module and owned by this project — the
algorithm is unchanged; only the Google-Earth/KML output stage of the original was
dropped (the companion sends the coordinate to the appliance map instead).

What it does, and nothing more:
  - decode a QR off a camera frame, trying darker/contrast-enhanced variants so a
    glaring phone screen still reads,
  - parse the agreed MacroDroid JSON {"name","message"} (tolerant; raw text on failure),
  - pull the first directly embedded decimal lat/lon pair, validated to Earth ranges.

No network, no files, no Windows control, no URL/DMS parsing — same scope lock as the
original. cv2 + numpy are required only for decode_qr_robust; the parsers are stdlib.
"""
from __future__ import annotations

import json
import math
import re
from typing import Optional, Tuple

try:
    import cv2  # type: ignore
except Exception:  # pragma: no cover - cv2 absent in some environments
    cv2 = None

try:
    import numpy as np  # type: ignore
except Exception:  # pragma: no cover
    np = None

# Direct decimal-pair patterns only — intentionally no map URLs or DMS (same as GMDS v1).
LABELED_COORD_RE = re.compile(
    r"(?i)\b(?:lat(?:itude)?)[\s:=]+([+-]?\d{1,2}(?:\.\d+))"
    r"[\s,;|/]+(?:lon(?:gitude)?|lng)[\s:=]+([+-]?\d{1,3}(?:\.\d+))"
)
PAIR_COORD_RE = re.compile(
    r"(?<![\d.])([+-]?\d{1,2}\.\d{3,})\s*[,;|/]\s*([+-]?\d{1,3}\.\d{3,})(?![\d.])"
)
SPACE_COORD_RE = re.compile(
    r"(?<![\d.])([+-]?\d{1,2}\.\d{4,})\s+([+-]?\d{1,3}\.\d{4,})(?![\d.])"
)


def valid_lat_lon(lat: float, lon: float) -> bool:
    return math.isfinite(lat) and math.isfinite(lon) and -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0


def extract_decimal_coordinates(text: str) -> Optional[Tuple[float, float]]:
    """Return the first directly embedded decimal latitude/longitude pair, or None."""
    for pattern in (LABELED_COORD_RE, PAIR_COORD_RE, SPACE_COORD_RE):
        for match in pattern.finditer(text):
            try:
                lat = float(match.group(1))
                lon = float(match.group(2))
            except (TypeError, ValueError):
                continue
            if valid_lat_lon(lat, lon):
                return lat, lon
    return None


def parse_macrodroid_qr(raw_text: str) -> Tuple[str, str]:
    """Parse the agreed MacroDroid JSON. Malformed/unknown content is returned as raw message."""
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return "Unknown Sender", raw_text

    if not isinstance(data, dict):
        return "Unknown Sender", raw_text

    sender = str(data.get("name", "Unknown Sender"))
    message_value = data.get("message", raw_text)
    if isinstance(message_value, (dict, list)):
        message = json.dumps(message_value, ensure_ascii=False)
    else:
        message = str(message_value)
    return sender, message


def decode_qr_robust(detector, frame, gamma: float):
    """Try the original image plus darker/contrast-enhanced variants for bright phone screens."""
    candidates = [frame]
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        candidates.append(gray)

        # Gamma > 1 darkens bright displays while preserving QR edge contrast.
        table = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)]).astype("uint8")
        dark = cv2.LUT(gray, table)
        candidates.append(dark)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(dark)
        candidates.append(clahe)

        _t, thresholded = cv2.threshold(clahe, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        candidates.append(thresholded)
    except Exception:
        pass

    for candidate in candidates:
        raw_text, points, straight = detector.detectAndDecode(candidate)
        if raw_text:
            return raw_text, points, straight
    return "", None, None


def decode_payload(raw_text: str):
    """Convenience: raw QR text -> (sender, message, coords_or_None). Pure stdlib."""
    sender, message = parse_macrodroid_qr(raw_text)
    coords = extract_decimal_coordinates(message)
    return sender, message, coords
