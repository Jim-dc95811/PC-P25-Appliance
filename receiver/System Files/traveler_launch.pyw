#!/usr/bin/env python3
"""
Claude McNally's P25 Receiver - single-window launcher (v3.26, voice-free).

Starts the GPS decoder and the map server as WINDOWLESS background processes
(no black command windows) and shows one small control window. The decoder reads
the radio audio from the splitter's feed (127.0.0.1:7355) -- it does NOT open the
sound card itself (the splitter owns the card). Open the map, Stop when done.
Closing this window stops everything.

Run by pythonw.exe (no console) from "Start Claude McNally P25 Receiver.bat".
"""
import os, sys, time, threading, subprocess, webbrowser
import tkinter as tk

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
URL = "http://localhost:8080"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0   # CREATE_NO_WINDOW


def default_maps():
    m = os.path.join(PKG, "Maps")
    try:
        os.makedirs(m, exist_ok=True)
    except OSError:
        pass
    return m


class App:
    def __init__(self, root):
        self.root = root
        self.dec = None
        self.srv = None
        os.environ.setdefault("LOOKOUT_MAP_ROOTS", default_maps())

        root.title("Claude McNally's P25 Receiver  v3.28")
        root.configure(bg="#0d141c")
        root.geometry("470x250")
        try:
            root.resizable(False, False)
        except Exception:
            pass

        tk.Label(root, text="CLAUDE McNALLY'S P25 RECEIVER", fg="#7fd1ff", bg="#0d141c",
                 font=("Segoe UI", 14, "bold")).pack(pady=(18, 2))
        tk.Label(root, text="Radio → live map  ·  built by Claude McNally",
                 fg="#c9a24b", bg="#0d141c", font=("Segoe UI", 9, "italic")).pack()
        tk.Label(root, text="Reads the radio audio from the splitter feed (127.0.0.1:7355).",
                 fg="#9fb3c8", bg="#0d141c", font=("Segoe UI", 9)).pack(pady=(12, 0))

        self.status = tk.Label(root, text="starting …", fg="#9fb3c8", bg="#0d141c")
        self.status.pack(pady=8)

        bf = tk.Frame(root, bg="#0d141c")
        bf.pack(pady=10)
        tk.Button(bf, text="Open the map", command=lambda: webbrowser.open(URL),
                  bg="#17344a", fg="#eaf4ff", activebackground="#1f4a68",
                  relief="flat", padx=14, pady=7).grid(row=0, column=0, padx=6)
        tk.Button(bf, text="Stop", command=self.stop,
                  bg="#5a1f1f", fg="#ffecec", activebackground="#7a2a2a",
                  relief="flat", padx=18, pady=7).grid(row=0, column=1, padx=6)

        tk.Label(root, text="Closing this window stops the receiver.",
                 fg="#5f7284", bg="#0d141c", font=("Segoe UI", 8)).pack(side="bottom", pady=8)

        root.protocol("WM_DELETE_WINDOW", self.stop)
        self.start()
        threading.Thread(target=self._open_browser, daemon=True).start()
        try:
            root.after(2000, self._health)       # watch the background processes; report if one dies
        except Exception:
            pass

    def _spawn(self, script, logname, *args):
        try:
            log = open(os.path.join(HERE, logname), "w", buffering=1, encoding="utf-8", errors="replace")
        except OSError:
            log = None
        try:
            return subprocess.Popen([sys.executable, os.path.join(HERE, script), *args],
                                    cwd=HERE, creationflags=NO_WINDOW,
                                    stdout=(log or subprocess.DEVNULL), stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL)
        except Exception as e:
            try: self.status.config(text="could not start %s (%s)" % (script, e), fg="#ff8a8a")
            except Exception: pass
            return None

    def _health(self):
        # The decoder + map server run windowless; if one dies the window must not keep
        # saying "running". Report it (with the log to check) instead of lying. Wrapped so
        # the watcher itself can never break the control window.
        try:
            dead = []
            if self.srv is not None and self.srv.poll() is not None: dead.append("map server")
            if self.dec is not None and self.dec.poll() is not None: dead.append("decoder")
            if dead:
                self.status.config(text="stopped: %s  ·  see System Files logs" % ", ".join(dead), fg="#ff8a8a")
        except Exception:
            pass
        try:
            self.root.after(2000, self._health)
        except Exception:
            pass

    def start(self):
        self.srv = self._spawn("units_kml.py", "map_server_log.txt")
        # The decoder reads the splitter feed (127.0.0.1:7355) -- no sound card, no --device.
        self.dec = self._spawn("traveler_pc.py", "decoder_log.txt", "--serve", "--self-gps")
        self.status.config(text="running  ·  map at %s" % URL, fg="#9fb3c8")

    def _open_browser(self):
        time.sleep(3)
        try:
            webbrowser.open(URL)
        except Exception:
            pass

    def stop(self):
        for p in (self.dec, self.srv):
            try:
                if p:
                    p.terminate()
            except Exception:
                pass
        try:
            self.root.destroy()
        except Exception:
            pass


if __name__ == "__main__":
    r = tk.Tk()
    App(r)
    r.mainloop()
