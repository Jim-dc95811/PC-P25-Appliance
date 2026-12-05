#!/usr/bin/env python3
"""
GMDS QR Receiver - Version 1.0.1 Gold Hotfix

Locked Version 1 scope:
- Decode a QR code from the Windows tablet camera with OpenCV.
- Parse MacroDroid JSON with keys "name" and "message".
- Find a directly embedded decimal latitude/longitude pair.
- Send the decoded coordinate to the offline map server as the destination pin.
- If no coordinates are present, show sender and original message.

Deliberately excluded from Version 1:
- Google Maps directions
- Internet or URL resolution
- COM ports, GPS input, PRAVE, F22, ADB/USB
- arbitrary QR commands or Windows control
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import json
import logging
import math
import os
import re
import sys
import time
import traceback
import urllib.request   # CHUNK 1b: POST the coordinate to the map server
from dataclasses import dataclass
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional, Tuple
from xml.sax.saxutils import escape

try:
    import cv2  # type: ignore
except Exception:
    cv2 = None

try:
    from PIL import Image, ImageTk  # type: ignore
except Exception:
    Image = None
    ImageTk = None

try:
    import tkinter as tk
    from tkinter import messagebox
except Exception as exc:  # pragma: no cover - Windows Python normally includes Tk
    raise SystemExit(f"Tkinter is required: {exc}")

APP_NAME = "GMDS QR Receiver"
APP_VERSION = "1.2 (map, camera toggle)"
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = SCRIPT_DIR / "GMDS_QR_Receiver_v1_0_1_Gold_Hotfix.ini"

# Direct decimal-pair patterns only. Version 1 intentionally does not parse map URLs or DMS.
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


@dataclass(frozen=True)
class AppConfig:
    root_dir: Path
    camera_index: int
    camera_width: int
    camera_height: int
    scan_interval_ms: int
    camera_retry_seconds: float
    camera_exposure: float
    exposure_step: float
    decode_gamma: float
    duplicate_suppression_seconds: float
    loader_refresh_seconds: float
    fullscreen: bool

    @property
    def log_dir(self) -> Path:
        return self.root_dir / "Logs"

    @property
    def log_file(self) -> Path:
        return self.log_dir / "GMDS_QR_Receiver.log"


def parse_bool(value: str, default: bool = False) -> bool:
    value = value.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    return default


def load_config(path: Path) -> AppConfig:
    parser = configparser.ConfigParser()
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    parser.read(path, encoding="utf-8")

    root_dir = Path(parser.get("Paths", "root_dir", fallback=r"C:\MyData\GMDS_QR_Receiver")).expanduser()
    return AppConfig(
        root_dir=root_dir,
        camera_index=parser.getint("Camera", "index", fallback=0),
        camera_width=parser.getint("Camera", "width", fallback=1280),
        camera_height=parser.getint("Camera", "height", fallback=720),
        scan_interval_ms=max(30, parser.getint("Camera", "scan_interval_ms", fallback=100)),
        camera_retry_seconds=max(1.0, parser.getfloat("Camera", "retry_seconds", fallback=3.0)),
        camera_exposure=parser.getfloat("Camera", "exposure", fallback=-6.0),
        exposure_step=max(0.25, parser.getfloat("Camera", "exposure_step", fallback=1.0)),
        decode_gamma=max(1.0, parser.getfloat("Camera", "decode_gamma", fallback=2.0)),
        duplicate_suppression_seconds=max(0.0, parser.getfloat("Behavior", "duplicate_suppression_seconds", fallback=5.0)),
        loader_refresh_seconds=max(0.5, parser.getfloat("Behavior", "loader_refresh_seconds", fallback=1.0)),
        fullscreen=parse_bool(parser.get("Display", "fullscreen", fallback="false")),
    )


def setup_logging(config: AppConfig) -> logging.Logger:
    config.log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("GMDS_QR_Receiver")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = RotatingFileHandler(config.log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    return logger


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temp, path)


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


# ---- CHUNK 1b: hand the decoded coordinate to the offline map server (option B) ----
MAP_SERVER_URL = "http://127.0.0.1:8080/destination"

# ---- v4.0: operator camera on/off. The map server (:8080) owns a single camera flag; the map's
#      CAMERA button and this reader both read/write it, so the device is released (not watching)
#      until the operator turns it on. Default OFF, fail closed. ----
CAMERA_FLAG_URL = "http://127.0.0.1:8080/camera.json"
CAMERA_SET_URL  = "http://127.0.0.1:8080/camera"
_noproxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def read_camera_flag() -> bool:
    """Is the operator asking for the camera? Default OFF on any error (fail closed = not watching)."""
    try:
        with _noproxy.open(CAMERA_FLAG_URL, timeout=2) as r:
            return bool(json.loads(r.read().decode("utf-8")).get("on", False))
    except Exception:
        return False

def set_camera_flag(on: bool) -> bool:
    """Write the shared flag (so closing the preview also turns the map's CAMERA button off)."""
    try:
        body = json.dumps({"on": bool(on)}).encode("utf-8")
        req = urllib.request.Request(CAMERA_SET_URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        _noproxy.open(req, timeout=3).read()
        return True
    except Exception:
        return False

def post_to_map_server(lat: float, lon: float, sender: str = "") -> bool:
    """Drop the destination pin on the offline map (:8080). Best-effort and fully
    isolated: any failure (server not running) is swallowed so the proven QR
    reader is never affected."""
    try:
        body = json.dumps({"lat": float(lat), "lon": float(lon),
                           "label": (sender or "")[:80]}).encode("utf-8")
        req = urllib.request.Request(MAP_SERVER_URL, data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=4).read()
        return True
    except Exception:
        return False


def safe_beep() -> None:
    """Play a conspicuous Windows acknowledgement without blocking the GUI for long."""
    try:
        import winsound
        try:
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
        except Exception:
            pass
        winsound.Beep(900, 100)
        winsound.Beep(1250, 160)
    except Exception:
        try:
            print("\a", end="", flush=True)
        except Exception:
            pass


def decode_qr_robust(detector, frame, gamma: float):
    """Try the original image plus darker/contrast-enhanced variants for bright phone screens."""
    candidates = [frame]
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        candidates.append(gray)

        # Gamma > 1 darkens bright displays while preserving QR edge contrast.
        import numpy as np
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


class QRReceiverApp:
    def __init__(self, root: tk.Tk, config: AppConfig, logger: logging.Logger) -> None:
        self.root = root
        self.config = config
        self.logger = logger
        self.detector = cv2.QRCodeDetector() if cv2 is not None else None
        self.capture = None
        self.capture_retry_at = 0.0
        self.scanning_enabled = True
        self.last_payload_hash = ""
        self.last_payload_time = 0.0
        self.fullscreen = config.fullscreen
        self.current_exposure = config.camera_exposure
        self._photo = None
        self.cam_shown = False   # v4.0: start hidden (camera OFF/not watching) until the operator turns it on

        self.root.title(f"{APP_NAME} - Version {APP_VERSION}")
        self.root.geometry("1000x780")
        self.root.minsize(820, 650)
        self.root.configure(bg="#0b1728")
        self.root.attributes("-fullscreen", self.fullscreen)
        # v4.0: the X and Escape HIDE the preview (and turn the shared flag off) rather than
        # killing the reader -- it keeps running so the camera is ready the instant it's turned
        # back on, and the orchestrator doesn't have to respawn it.
        self.root.bind("<Escape>", lambda _e: self.hide_camera(post=True))
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.protocol("WM_DELETE_WINDOW", lambda: self.hide_camera(post=True))
        self.root.report_callback_exception = self.report_callback_exception

        self.title_label = tk.Label(
            root, text="GMDS QR Receiver", font=("Segoe UI", 28, "bold"),
            fg="white", bg="#0b1728"
        )
        self.title_label.pack(pady=(18, 2))

        self.instruction_label = tk.Label(
            root, text="Hold phone to camera", font=("Segoe UI", 18),
            fg="#dce8f5", bg="#0b1728"
        )
        self.instruction_label.pack(pady=(0, 4))

        self.exposure_frame = tk.Frame(root, bg="#0b1728")
        self.exposure_frame.pack(pady=(0, 6))
        self.darker_button = tk.Button(
            self.exposure_frame, text="Darker", command=lambda: self.adjust_exposure(-self.config.exposure_step),
            font=("Segoe UI", 11, "bold"), padx=14, pady=4
        )
        self.darker_button.pack(side="left", padx=6)
        self.exposure_var = tk.StringVar(value=f"Camera exposure: {self.current_exposure:g}")
        self.exposure_label = tk.Label(
            self.exposure_frame, textvariable=self.exposure_var, font=("Segoe UI", 11),
            fg="#dce8f5", bg="#0b1728"
        )
        self.exposure_label.pack(side="left", padx=8)
        self.brighter_button = tk.Button(
            self.exposure_frame, text="Brighter", command=lambda: self.adjust_exposure(self.config.exposure_step),
            font=("Segoe UI", 11, "bold"), padx=14, pady=4
        )
        self.brighter_button.pack(side="left", padx=6)

        self.video_frame = tk.Frame(root, bg="#13263d", bd=2, relief="ridge")
        self.video_frame.pack(fill="both", expand=True, padx=26, pady=8)
        self.video_label = tk.Label(
            self.video_frame, text="Starting camera...", font=("Segoe UI", 18),
            fg="#dce8f5", bg="#13263d"
        )
        self.video_label.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Waiting for QR Code...")
        self.status_label = tk.Label(
            root, textvariable=self.status_var, font=("Segoe UI", 20, "bold"),
            fg="#68d391", bg="#0b1728"
        )
        self.status_label.pack(pady=(8, 4))

        self.message_panel = tk.Frame(root, bg="#f5f7fa", bd=2, relief="groove")
        self.message_title = tk.Label(
            self.message_panel, text="No GPS Coordinates Decoded",
            font=("Segoe UI", 20, "bold"), fg="#9b2c2c", bg="#f5f7fa"
        )
        self.message_title.pack(pady=(18, 8))
        self.message_sender = tk.Label(
            self.message_panel, text="", font=("Segoe UI", 13, "bold"),
            fg="#1a202c", bg="#f5f7fa", wraplength=850, justify="left"
        )
        self.message_sender.pack(anchor="w", padx=24)
        self.message_body = tk.Text(
            self.message_panel, height=10, wrap="word", font=("Segoe UI", 12),
            bg="white", fg="#1a202c", relief="sunken", bd=1
        )
        self.message_body.pack(fill="both", expand=True, padx=24, pady=10)
        self.scan_again_button = tk.Button(
            self.message_panel, text="Close and Scan Again", command=self.resume_scanning,
            font=("Segoe UI", 14, "bold"), padx=24, pady=10
        )
        self.scan_again_button.pack(pady=(0, 18))

        self.success_panel = tk.Frame(root, bg="#eefcf3", bd=2, relief="groove")
        self.success_title = tk.Label(
            self.success_panel, text="PIN DROPPED", font=("Segoe UI", 28, "bold"),
            fg="#1f7a3f", bg="#eefcf3"
        )
        self.success_title.pack(pady=(36, 12))
        self.success_detail = tk.Label(
            self.success_panel, text="", font=("Segoe UI", 16),
            fg="#1a202c", bg="#eefcf3", wraplength=850, justify="center"
        )
        self.success_detail.pack(padx=24, pady=8)
        self.success_close_button = tk.Button(
            self.success_panel, text="Close and Scan Again", command=self.resume_scanning,
            font=("Segoe UI", 15, "bold"), padx=28, pady=12
        )
        self.success_close_button.pack(pady=(22, 36))

        self.logger.info("START application=%s version=%s camera_index=%s", APP_NAME, APP_VERSION, config.camera_index)

        if cv2 is None:
            self.status_var.set("OpenCV is not installed. Run INSTALL_REQUIRED_PYTHON_PACKAGES.bat")
            self.status_label.configure(fg="#fc8181")
            messagebox.showerror(
                "OpenCV required",
                "The Python package 'opencv-python' is not installed.\n\n"
                "Run INSTALL_REQUIRED_PYTHON_PACKAGES.bat, then start the receiver again."
            )
            return

        # v4.0 default OFF: start hidden, camera released. The map's CAMERA button flips the
        # /camera flag; sync_camera_flag() brings the preview up on demand and drops it on close.
        self.root.withdraw()
        self.root.after(100, self.camera_loop)        # loop runs but is gated on cam_shown
        self.root.after(300, self.sync_camera_flag)   # watch the shared flag

    def toggle_fullscreen(self, _event=None) -> None:
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def report_callback_exception(self, exc_type, exc_value, exc_tb) -> None:
        detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        self.logger.error("TK_CALLBACK_ERROR\n%s", detail)
        self.status_var.set("Recovered from an internal error. Returning to scanner...")
        self.status_label.configure(fg="#f6ad55")
        self.root.after(2000, self.resume_scanning)

    def open_camera(self) -> bool:
        if self.capture is not None and self.capture.isOpened():
            return True
        now = time.monotonic()
        if now < self.capture_retry_at:
            return False
        self.capture_retry_at = now + self.config.camera_retry_seconds
        try:
            cap = cv2.VideoCapture(self.config.camera_index, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(self.config.camera_index)
            if not cap.isOpened():
                cap.release()
                self.status_var.set(f"Camera {self.config.camera_index} unavailable - retrying...")
                self.status_label.configure(fg="#f6ad55")
                self.logger.warning("CAMERA_OPEN_FAILED index=%s", self.config.camera_index)
                return False
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.camera_width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.camera_height)
            # DirectShow commonly uses 0.25 for manual exposure. Unsupported cameras simply ignore it.
            auto_ok = cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
            exposure_ok = cap.set(cv2.CAP_PROP_EXPOSURE, self.current_exposure)
            actual_exposure = cap.get(cv2.CAP_PROP_EXPOSURE)
            self.logger.info(
                "CAMERA_EXPOSURE requested=%s actual=%s auto_set=%s exposure_set=%s",
                self.current_exposure, actual_exposure, auto_ok, exposure_ok
            )
            self.capture = cap
            self.status_var.set("Waiting for QR Code...")
            self.status_label.configure(fg="#68d391")
            self.logger.info("CAMERA_OPEN_OK index=%s", self.config.camera_index)
            return True
        except Exception:
            self.logger.exception("CAMERA_OPEN_EXCEPTION")
            self.status_var.set("Camera error - retrying...")
            self.status_label.configure(fg="#f6ad55")
            return False

    def adjust_exposure(self, delta: float) -> None:
        self.current_exposure = max(-13.0, min(0.0, self.current_exposure + delta))
        self.exposure_var.set(f"Camera exposure: {self.current_exposure:g}")
        applied = False
        actual = None
        if self.capture is not None and self.capture.isOpened():
            try:
                self.capture.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
                applied = bool(self.capture.set(cv2.CAP_PROP_EXPOSURE, self.current_exposure))
                actual = self.capture.get(cv2.CAP_PROP_EXPOSURE)
            except Exception:
                self.logger.exception("CAMERA_EXPOSURE_ADJUST_FAILED")
        self.logger.info("CAMERA_EXPOSURE_ADJUST requested=%s actual=%s applied=%s", self.current_exposure, actual, applied)
        self.status_var.set("Camera made darker" if delta < 0 else "Camera made brighter")
        self.status_label.configure(fg="#63b3ed")
        self.root.after(1200, self.restore_waiting_status)

    def restore_waiting_status(self) -> None:
        if self.scanning_enabled and not self.message_panel.winfo_manager() and not self.success_panel.winfo_manager():
            self.status_var.set("Waiting for QR Code...")
            self.status_label.configure(fg="#68d391")

    def camera_loop(self) -> None:
        try:
            if not self.cam_shown:
                return                       # camera OFF -> don't open/read the device (finally reschedules)
            if not self.open_camera():
                return

            ok, frame = self.capture.read()
            if not ok or frame is None:
                self.logger.warning("CAMERA_READ_FAILED")
                self.release_camera()
                return

            self.update_preview(frame)
            if self.scanning_enabled and self.detector is not None:
                raw_text, points, _straight = decode_qr_robust(self.detector, frame, self.config.decode_gamma)
                if raw_text:
                    self.handle_decoded_payload(raw_text)
        except Exception:
            self.logger.exception("CAMERA_LOOP_EXCEPTION")
            self.status_var.set("Camera loop recovered - retrying...")
            self.status_label.configure(fg="#f6ad55")
            self.release_camera()
        finally:
            if self.root.winfo_exists():
                self.root.after(self.config.scan_interval_ms, self.camera_loop)

    def update_preview(self, frame) -> None:
        if Image is None or ImageTk is None:
            self.video_label.configure(text="Camera active - Pillow preview unavailable")
            return
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(rgb)
        max_w = max(640, self.video_frame.winfo_width() - 20)
        max_h = max(360, self.video_frame.winfo_height() - 20)
        image.thumbnail((max_w, max_h))
        self._photo = ImageTk.PhotoImage(image=image)
        self.video_label.configure(image=self._photo, text="")

    def handle_decoded_payload(self, raw_text: str) -> None:
        now = time.monotonic()
        payload_hash = hashlib.sha256(raw_text.encode("utf-8", errors="replace")).hexdigest()
        if payload_hash == self.last_payload_hash and now - self.last_payload_time < self.config.duplicate_suppression_seconds:
            return
        self.last_payload_hash = payload_hash
        self.last_payload_time = now
        self.scanning_enabled = False
        safe_beep()

        sender, message = parse_macrodroid_qr(raw_text)
        coords = extract_decimal_coordinates(message)
        self.logger.info("QR_DECODE sender=%r raw_sha256=%s coordinates=%s", sender, payload_hash, coords)

        if coords is None:
            self.show_no_coordinates(sender, message)
            return

        lat, lon = coords
        posted = post_to_map_server(lat, lon, sender)   # option B: drop the pin on the offline map (:8080)
        self.logger.info("MAP_POST ok=%s lat=%.7f lon=%.7f sender=%r", posted, lat, lon, sender)
        if not posted:
            self.status_var.set("Map not reachable - is the receiver running?")
            self.status_label.configure(fg="#fc8181")
            self.root.after(3000, self.resume_scanning)
            return

        self.show_success(sender, lat, lon)

    def show_success(self, sender: str, lat: float, lon: float) -> None:
        self.video_frame.pack_forget()
        sender_display = sender.strip() or "Unknown Sender"
        self.success_detail.configure(
            text=f"{sender_display} - Dispatch Location\n{lat:.7f}, {lon:.7f}"
        )
        self.success_panel.pack(fill="both", expand=True, padx=28, pady=12, before=self.status_label)
        self.status_var.set("Destination sent to the map")
        self.status_label.configure(fg="#68d391")

    def show_no_coordinates(self, sender: str, message: str) -> None:
        self.video_frame.pack_forget()
        self.message_sender.configure(text=f"From: {sender}")
        self.message_body.configure(state="normal")
        self.message_body.delete("1.0", "end")
        self.message_body.insert("1.0", message)
        self.message_body.configure(state="disabled")
        self.message_panel.pack(fill="both", expand=True, padx=28, pady=12, before=self.status_label)
        self.status_var.set("No GPS Coordinates Decoded")
        self.status_label.configure(fg="#fc8181")
        self.logger.warning("NO_COORDINATES sender=%r message=%r", sender, message)

    def resume_scanning(self) -> None:
        if self.message_panel.winfo_manager():
            self.message_panel.pack_forget()
        if self.success_panel.winfo_manager():
            self.success_panel.pack_forget()
        if not self.video_frame.winfo_manager():
            self.video_frame.pack(fill="both", expand=True, padx=26, pady=8, before=self.status_label)
        self.scanning_enabled = True
        self.status_var.set("Waiting for QR Code...")
        self.status_label.configure(fg="#68d391")

    def release_camera(self) -> None:
        if self.capture is not None:
            try:
                self.capture.release()
            except Exception:
                pass
            self.capture = None

    # ---- v4.0: operator camera on/off, driven by the shared /camera flag ----
    def show_camera(self) -> None:
        """Bring the preview up ON TOP of the map, but positioned BELOW the map's top bar so the
        CAMERA button stays visible/clickable (y offset clears the ~46px bar). Then start scanning."""
        self.cam_shown = True
        try:
            self.fullscreen = False
            self.root.attributes("-fullscreen", False)   # never cover the whole screen (the bar must show)
            self.root.deiconify()
            self.root.geometry("1000x760+40+74")         # top at y=74 -> clear of the map's top bar
            self.root.attributes("-topmost", True)       # rise above the full-screen map while scanning
            self.root.lift()
        except Exception:
            self.logger.exception("CAMERA_SHOW")
        self.resume_scanning()

    def hide_camera(self, post: bool = False) -> None:
        """Drop the preview and release the camera (stop watching). post=True when the operator
        closed it here (X / Escape), so the shared flag goes off too and the map button follows."""
        self.cam_shown = False
        self.release_camera()
        try:
            self.root.attributes("-topmost", False)
            self.root.withdraw()
        except Exception:
            pass
        if post:
            set_camera_flag(False)

    def sync_camera_flag(self) -> None:
        """Poll the map server's camera flag and show/hide the preview to match. The flag is the
        single source of truth, written by BOTH the map's CAMERA button and this reader's X."""
        try:
            on = read_camera_flag()
            if on and not self.cam_shown:
                self.show_camera()
            elif (not on) and self.cam_shown:
                self.hide_camera(post=False)   # flag already off (map button) -> just hide, don't re-POST
        except Exception:
            self.logger.exception("CAMERA_FLAG_SYNC")
        finally:
            if self.root.winfo_exists():
                self.root.after(600, self.sync_camera_flag)

    def close(self) -> None:
        self.logger.info("STOP user_exit")
        self.release_camera()
        self.root.destroy()


def run_image_test(image_path: Path, config: AppConfig, logger: logging.Logger) -> int:
    """Decode one QR image without opening the camera; useful for bench testing."""
    if cv2 is None:
        print("ERROR: opencv-python is not installed.")
        return 2
    image = cv2.imread(str(image_path))
    if image is None:
        print(f"ERROR: Could not read image: {image_path}")
        return 2
    detector = cv2.QRCodeDetector()
    raw_text, _points, _straight = decode_qr_robust(detector, image, config.decode_gamma)
    if not raw_text:
        print("ERROR: No QR code decoded.")
        return 3
    sender, message = parse_macrodroid_qr(raw_text)
    coords = extract_decimal_coordinates(message)
    print(f"Decoded sender: {sender}")
    print(f"Decoded message: {message}")
    if coords is None:
        print("No GPS Coordinates Decoded")
        return 4
    lat, lon = coords
    posted = post_to_map_server(lat, lon, sender)
    logger.info("IMAGE_TEST_MAP_POST image=%s lat=%s lon=%s ok=%s", image_path, lat, lon, posted)
    print(f"Decoded coordinate: {lat:.7f}, {lon:.7f}")
    print(f"Posted to map: {posted}")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=f"{APP_NAME} - Version {APP_VERSION}")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--test-image", type=Path, help="Decode one QR image and POST it to the map without opening the camera.")
    args = ap.parse_args(argv)

    try:
        config = load_config(args.config)
    except Exception as exc:
        print(f"CONFIGURATION ERROR: {exc}")
        return 2

    logger = setup_logging(config)
    try:
        config.root_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        logger.exception("STARTUP_PATH_FAILURE")
        print(f"ERROR: Could not prepare {config.root_dir}. See {config.log_file}")
        return 2

    if args.test_image:
        return run_image_test(args.test_image, config, logger)

    root = tk.Tk()
    QRReceiverApp(root, config, logger)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
