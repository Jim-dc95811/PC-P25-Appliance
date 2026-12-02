#!/usr/bin/env python3
"""
Directions Capture — the appliance's camera-side companion for offline directions.

The unit's tablet camera reads a QR a dispatcher shares in Teams; this program decodes
the destination and hands it to the appliance map, where it lands as a destination pin
(and, later, the route to it). It is the clean appliance rebuild of the capture idea:
the proven decode engine is kept as a sealed module (qr_decode.py), and the Google-Earth
KML output of the original is replaced by a small isolated HTTP feed the map reads.

Design:
  - One coherent program. Camera + decode + a tiny local HTTP server, nothing else.
  - ISOLATED by default: the server runs in its own thread and holds only the current
    destination. If the camera stalls, the server keeps serving the last destination; if
    the server can't bind, the camera UI still runs. Neither can take the other down, and
    neither touches the receiver, its GPS feed, or its map server.
  - No files written but a rotating log. No network calls out. No Windows control. The QR
    payload is only ever decoded, range-checked, and served as JSON / shown as text.

The map (receiver/System Files/map.html) polls GET /destination.json on this port and
draws one destination marker. Clearing the destination removes it.
"""
from __future__ import annotations

import argparse
import configparser
import hashlib
import json
import logging
import threading
import time
import traceback
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

import qr_decode  # sealed decode kernel (GMDS-derived, owned here)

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
except Exception as exc:  # pragma: no cover - Windows Python includes Tk
    raise SystemExit(f"Tkinter is required: {exc}")

APP_NAME = "Directions Capture"
APP_VERSION = "1.0"
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_CONFIG = SCRIPT_DIR / "directions_capture.ini"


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
    server_host: str
    server_port: int
    fullscreen: bool

    @property
    def log_dir(self) -> Path:
        return self.root_dir / "Logs"

    @property
    def log_file(self) -> Path:
        return self.log_dir / "Directions_Capture.log"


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
    root_dir = Path(parser.get("Paths", "root_dir", fallback=r"C:\MyData\Directions_Capture")).expanduser()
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
        server_host=parser.get("Server", "host", fallback="0.0.0.0").strip() or "0.0.0.0",
        server_port=parser.getint("Server", "port", fallback=8090),
        fullscreen=parse_bool(parser.get("Display", "fullscreen", fallback="false")),
    )


def setup_logging(config: AppConfig) -> logging.Logger:
    config.log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("Directions_Capture")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = RotatingFileHandler(config.log_file, maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    return logger


# ----------------------------------------------------------------------------
# Destination state — the single thing the server serves. Thread-safe.
# ----------------------------------------------------------------------------
class DestinationState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._dest: Optional[dict] = None

    def set(self, lat: float, lon: float, label: str, message: str) -> dict:
        d = {
            "lat": round(float(lat), 7),
            "lon": round(float(lon), 7),
            "label": (label or "").strip(),
            "message": message or "",
            "ts": time.time(),
            "iso": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with self._lock:
            self._dest = d
        return d

    def clear(self) -> None:
        with self._lock:
            self._dest = None

    def snapshot(self) -> dict:
        with self._lock:
            return dict(self._dest) if self._dest else {}


class _Handler(BaseHTTPRequestHandler):
    # The server instance carries .state; the map polls /destination.json cross-origin.
    def _send(self, code: int, body: bytes, ctype: str = "application/json") -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")  # map is served from :8080, polls us here
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # a viewer navigated away mid-response; nothing to do

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0].rstrip("/")
        if path in ("/destination.json", "/destination"):
            self._send(200, json.dumps(self.server.state.snapshot()).encode("utf-8"))
        elif path == "/clear":
            self.server.state.clear()
            self._send(200, b'{"ok":true}')
        elif path in ("", "/", "/health"):
            self._send(200, b"Directions Capture - destination feed is up. See /destination.json", "text/plain; charset=utf-8")
        else:
            self._send(404, b'{"error":"not found"}')

    def log_message(self, *_a) -> None:  # silence default stderr spam
        return


def start_server(config: AppConfig, state: DestinationState, logger: logging.Logger):
    """Start the destination feed in a daemon thread. Returns the server, or None on failure."""
    try:
        httpd = ThreadingHTTPServer((config.server_host, config.server_port), _Handler)
        httpd.state = state  # type: ignore[attr-defined]
        httpd.daemon_threads = True
        t = threading.Thread(target=httpd.serve_forever, name="dest-feed", daemon=True)
        t.start()
        logger.info("SERVER_UP host=%s port=%s", config.server_host, config.server_port)
        return httpd
    except Exception:
        logger.exception("SERVER_BIND_FAILED host=%s port=%s", config.server_host, config.server_port)
        return None


def safe_beep() -> None:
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


# ----------------------------------------------------------------------------
# The Tk app — camera + decode + confirmation. Mirrors the proven camera handling.
# ----------------------------------------------------------------------------
class CaptureApp:
    def __init__(self, root: tk.Tk, config: AppConfig, state: DestinationState,
                 server_ok: bool, logger: logging.Logger) -> None:
        self.root = root
        self.config = config
        self.state = state
        self.server_ok = server_ok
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

        root.title(f"{APP_NAME} - Version {APP_VERSION}")
        root.geometry("1000x780")
        root.minsize(820, 650)
        root.configure(bg="#0b1728")
        root.attributes("-fullscreen", self.fullscreen)
        root.bind("<Escape>", lambda _e: self.close())
        root.bind("<F11>", self.toggle_fullscreen)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.report_callback_exception = self.report_callback_exception

        tk.Label(root, text="Directions Capture", font=("Segoe UI", 28, "bold"),
                 fg="white", bg="#0b1728").pack(pady=(18, 2))
        tk.Label(root, text="Hold the dispatch QR to the camera", font=("Segoe UI", 18),
                 fg="#dce8f5", bg="#0b1728").pack(pady=(0, 4))

        ef = tk.Frame(root, bg="#0b1728"); ef.pack(pady=(0, 6))
        tk.Button(ef, text="Darker", command=lambda: self.adjust_exposure(-config.exposure_step),
                  font=("Segoe UI", 11, "bold"), padx=14, pady=4).pack(side="left", padx=6)
        self.exposure_var = tk.StringVar(value=f"Camera exposure: {self.current_exposure:g}")
        tk.Label(ef, textvariable=self.exposure_var, font=("Segoe UI", 11),
                 fg="#dce8f5", bg="#0b1728").pack(side="left", padx=8)
        tk.Button(ef, text="Brighter", command=lambda: self.adjust_exposure(config.exposure_step),
                  font=("Segoe UI", 11, "bold"), padx=14, pady=4).pack(side="left", padx=6)

        self.video_frame = tk.Frame(root, bg="#13263d", bd=2, relief="ridge")
        self.video_frame.pack(fill="both", expand=True, padx=26, pady=8)
        self.video_label = tk.Label(self.video_frame, text="Starting camera...", font=("Segoe UI", 18),
                                    fg="#dce8f5", bg="#13263d")
        self.video_label.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Waiting for a dispatch QR...")
        self.status_label = tk.Label(root, textvariable=self.status_var, font=("Segoe UI", 20, "bold"),
                                     fg="#68d391", bg="#0b1728")
        self.status_label.pack(pady=(8, 4))

        feed = (f"Destination feed: http://<this box>:{config.server_port}/destination.json"
                if server_ok else
                f"Destination feed DID NOT START on port {config.server_port} - see the log")
        self.feed_label = tk.Label(root, text=feed, font=("Consolas", 10),
                                   fg=("#91a7bd" if server_ok else "#fc8181"), bg="#0b1728")
        self.feed_label.pack(pady=(0, 12))

        # Success panel (coordinates found -> sent to the map)
        self.success_panel = tk.Frame(root, bg="#eefcf3", bd=2, relief="groove")
        tk.Label(self.success_panel, text="DESTINATION SENT", font=("Segoe UI", 28, "bold"),
                 fg="#1f7a3f", bg="#eefcf3").pack(pady=(34, 12))
        self.success_detail = tk.Label(self.success_panel, text="", font=("Segoe UI", 16),
                                       fg="#1a202c", bg="#eefcf3", wraplength=850, justify="center")
        self.success_detail.pack(padx=24, pady=8)
        sbtns = tk.Frame(self.success_panel, bg="#eefcf3"); sbtns.pack(pady=(16, 34))
        tk.Button(sbtns, text="Scan Again", command=self.resume_scanning,
                  font=("Segoe UI", 15, "bold"), padx=28, pady=12).pack(side="left", padx=8)
        tk.Button(sbtns, text="Clear Destination", command=self.clear_destination,
                  font=("Segoe UI", 15, "bold"), padx=24, pady=12).pack(side="left", padx=8)

        # No-coordinates panel (sender + message shown)
        self.message_panel = tk.Frame(root, bg="#f5f7fa", bd=2, relief="groove")
        tk.Label(self.message_panel, text="No coordinates in that QR", font=("Segoe UI", 20, "bold"),
                 fg="#9b2c2c", bg="#f5f7fa").pack(pady=(18, 8))
        self.message_sender = tk.Label(self.message_panel, text="", font=("Segoe UI", 13, "bold"),
                                       fg="#1a202c", bg="#f5f7fa", wraplength=850, justify="left")
        self.message_sender.pack(anchor="w", padx=24)
        self.message_body = tk.Text(self.message_panel, height=9, wrap="word", font=("Segoe UI", 12),
                                    bg="white", fg="#1a202c", relief="sunken", bd=1)
        self.message_body.pack(fill="both", expand=True, padx=24, pady=10)
        tk.Button(self.message_panel, text="Scan Again", command=self.resume_scanning,
                  font=("Segoe UI", 14, "bold"), padx=24, pady=10).pack(pady=(0, 18))

        self.logger.info("START %s v%s camera_index=%s server_ok=%s", APP_NAME, APP_VERSION,
                         config.camera_index, server_ok)

        if cv2 is None:
            self.status_var.set("OpenCV is not installed. Run INSTALL_REQUIRED_PYTHON_PACKAGES.bat")
            self.status_label.configure(fg="#fc8181")
            messagebox.showerror("OpenCV required",
                                 "The Python package 'opencv-python' is not installed.\n\n"
                                 "Run INSTALL_REQUIRED_PYTHON_PACKAGES.bat, then start again.")
            return
        self.root.after(100, self.camera_loop)

    # ---- UI helpers ----
    def toggle_fullscreen(self, _event=None) -> None:
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def report_callback_exception(self, exc_type, exc_value, exc_tb) -> None:
        detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        self.logger.error("TK_CALLBACK_ERROR\n%s", detail)
        self.status_var.set("Recovered from an internal error. Returning to scanner...")
        self.status_label.configure(fg="#f6ad55")
        self.root.after(2000, self.resume_scanning)

    def adjust_exposure(self, delta: float) -> None:
        self.current_exposure = max(-13.0, min(0.0, self.current_exposure + delta))
        self.exposure_var.set(f"Camera exposure: {self.current_exposure:g}")
        if self.capture is not None and self.capture.isOpened():
            try:
                self.capture.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
                self.capture.set(cv2.CAP_PROP_EXPOSURE, self.current_exposure)
            except Exception:
                self.logger.exception("CAMERA_EXPOSURE_ADJUST_FAILED")
        self.status_var.set("Camera made darker" if delta < 0 else "Camera made brighter")
        self.status_label.configure(fg="#63b3ed")
        self.root.after(1200, self.restore_waiting_status)

    def restore_waiting_status(self) -> None:
        if self.scanning_enabled and not self.message_panel.winfo_manager() and not self.success_panel.winfo_manager():
            self.status_var.set("Waiting for a dispatch QR...")
            self.status_label.configure(fg="#68d391")

    # ---- Camera ----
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
            cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
            cap.set(cv2.CAP_PROP_EXPOSURE, self.current_exposure)
            self.capture = cap
            self.status_var.set("Waiting for a dispatch QR...")
            self.status_label.configure(fg="#68d391")
            self.logger.info("CAMERA_OPEN_OK index=%s", self.config.camera_index)
            return True
        except Exception:
            self.logger.exception("CAMERA_OPEN_EXCEPTION")
            self.status_var.set("Camera error - retrying...")
            self.status_label.configure(fg="#f6ad55")
            return False

    def camera_loop(self) -> None:
        try:
            if not self.open_camera():
                return
            ok, frame = self.capture.read()
            if not ok or frame is None:
                self.logger.warning("CAMERA_READ_FAILED")
                self.release_camera()
                return
            self.update_preview(frame)
            if self.scanning_enabled and self.detector is not None:
                raw_text, _pts, _s = qr_decode.decode_qr_robust(self.detector, frame, self.config.decode_gamma)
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
        image.thumbnail((max(640, self.video_frame.winfo_width() - 20),
                         max(360, self.video_frame.winfo_height() - 20)))
        self._photo = ImageTk.PhotoImage(image=image)
        self.video_label.configure(image=self._photo, text="")

    # ---- Decode handling ----
    def handle_decoded_payload(self, raw_text: str) -> None:
        now = time.monotonic()
        payload_hash = hashlib.sha256(raw_text.encode("utf-8", errors="replace")).hexdigest()
        if payload_hash == self.last_payload_hash and now - self.last_payload_time < self.config.duplicate_suppression_seconds:
            return
        self.last_payload_hash = payload_hash
        self.last_payload_time = now
        self.scanning_enabled = False
        safe_beep()

        sender, message, coords = qr_decode.decode_payload(raw_text)
        self.logger.info("QR_DECODE sender=%r raw_sha256=%s coordinates=%s", sender, payload_hash, coords)
        if coords is None:
            self.show_no_coordinates(sender, message)
            return
        lat, lon = coords
        self.state.set(lat, lon, sender, message)
        self.logger.info("DESTINATION_SET lat=%.7f lon=%.7f label=%r", lat, lon, sender)
        self.show_success(sender, lat, lon)

    def show_success(self, sender: str, lat: float, lon: float) -> None:
        self.video_frame.pack_forget()
        label = sender.strip() or "Destination"
        self.success_detail.configure(text=f"{label}\n{lat:.7f}, {lon:.7f}\n\nNow on every map on this box.")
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
        self.status_var.set("No coordinates in that QR")
        self.status_label.configure(fg="#fc8181")
        self.logger.warning("NO_COORDINATES sender=%r message=%r", sender, message)

    def clear_destination(self) -> None:
        self.state.clear()
        self.logger.info("DESTINATION_CLEARED")
        self.status_var.set("Destination cleared")
        self.resume_scanning()

    def resume_scanning(self) -> None:
        if self.message_panel.winfo_manager():
            self.message_panel.pack_forget()
        if self.success_panel.winfo_manager():
            self.success_panel.pack_forget()
        if not self.video_frame.winfo_manager():
            self.video_frame.pack(fill="both", expand=True, padx=26, pady=8, before=self.status_label)
        self.scanning_enabled = True
        self.status_var.set("Waiting for a dispatch QR...")
        self.status_label.configure(fg="#68d391")

    def release_camera(self) -> None:
        if self.capture is not None:
            try:
                self.capture.release()
            except Exception:
                pass
            self.capture = None

    def close(self) -> None:
        self.logger.info("STOP user_exit")
        self.release_camera()
        self.root.destroy()


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=f"{APP_NAME} - Version {APP_VERSION}")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = ap.parse_args(argv)

    try:
        config = load_config(args.config)
    except Exception as exc:
        print(f"CONFIGURATION ERROR: {exc}")
        return 2
    logger = setup_logging(config)

    state = DestinationState()
    httpd = start_server(config, state, logger)   # isolated; None if it couldn't bind (app still runs)

    root = tk.Tk()
    CaptureApp(root, config, state, server_ok=(httpd is not None), logger=logger)
    root.mainloop()
    if httpd is not None:
        try:
            httpd.shutdown()
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
