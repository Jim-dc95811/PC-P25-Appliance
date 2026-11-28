"""
P25 Appliance Map Viewer -- a single-purpose, chrome-less kiosk window.

Shows ONLY the live map, full-screen: no tabs, no address bar, no menus,
no history, no session-restore. It uses the WebView2 (Chromium) engine that
already ships with Windows 11, so Edge is no longer a variable in the box.

Self-healing display: until the map server answers it shows a "starting"
page; it switches to the map on its own when the server is up, and falls
back to the starting page if the server ever drops, then reloads when it
returns. Close with Alt+F4.
"""
import time
import urllib.request
import webview

# 127.0.0.1 (not "localhost") so we hit the IPv4 the map server binds (0.0.0.0);
# "localhost" can resolve to IPv6 ::1 first and miss it.
URL = "http://127.0.0.1:8080/"

# A reachability opener that ignores any system proxy (localhost must be direct).
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

STARTING = """<!doctype html><html><head><meta charset="utf-8">
<style>html,body{margin:0;height:100%;background:#0d141c;color:#9fb3c8;
font-family:'Segoe UI',sans-serif;display:flex;align-items:center;
justify-content:center;flex-direction:column}
.d{font-size:22px;letter-spacing:.5px}
.s{margin-top:12px;font-size:13px;color:#5f7284}</style></head><body>
<div class="d">Starting the map&hellip;</div>
<div class="s">The receiver is coming up. This screen switches over by itself.</div>
</body></html>"""


def _server_up():
    try:
        _opener.open(URL, timeout=2)
        return True
    except Exception:
        return False


def _run(window):
    showing_map = False
    while True:
        if _server_up():
            if not showing_map:
                try:
                    window.load_url(URL)
                    showing_map = True
                except Exception:
                    pass
        else:
            if showing_map:
                try:
                    window.load_html(STARTING)
                    showing_map = False
                except Exception:
                    pass
        time.sleep(3)


if __name__ == "__main__":
    win = webview.create_window("P25 Appliance", html=STARTING, fullscreen=True)
    webview.start(_run, win)
