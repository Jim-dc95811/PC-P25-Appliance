// P25 Display -- a minimal WebView2 host for the appliance's own screen.
//
// Purpose: show ONLY the local map (http://127.0.0.1:8080/) full-screen, with
// none of a browser's application layer -- no tabs, no address bar, no history,
// no session-restore, no update UI. It reuses the proven Chromium engine
// (WebView2, already present on Windows 11) inside a window we fully control.
//
// Reliability (the whole point):
//   * Probes the map server's port first and only loads the map once it answers,
//     so the browser's built-in "can't reach this page" error NEVER shows --
//     until the server is up, a clean black "waiting" screen is displayed.
//     Launch order never matters; if the server later drops, it falls back to
//     the waiting screen and reconnects on its own.
//   * If the rendering engine ever crashes, it reloads itself.
//   * borderless, maximized, black background, no browser accelerator keys.
//
// Esc MINIMIZES it to the taskbar (tap the taskbar icon to bring the map back);
// Alt+F4 closes it outright. Handled at the WebView2 level, since the engine
// takes keyboard focus. Optional first argument overrides the URL.

using System;
using System.Drawing;
using System.Windows.Forms;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;

namespace P25Display
{
    static class Program
    {
        [STAThread]
        static void Main(string[] args)
        {
            Application.SetHighDpiMode(HighDpiMode.PerMonitorV2); // crisp on hi-DPI tablet
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            string url = (args.Length > 0 && args[0].Length > 0) ? args[0] : "http://127.0.0.1:8080/";
            Application.Run(new DisplayForm(url));
        }
    }

    public class DisplayForm : Form
    {
        private static readonly string WAITING_HTML =
            "<html><head><meta name='color-scheme' content='dark'></head>" +
            "<body style='margin:0;height:100vh;background:#000;color:#3a3a3a;" +
            "font-family:Segoe UI,Arial,sans-serif;display:flex;align-items:center;" +
            "justify-content:center'><div style='font-size:20px'>" +
            "P25 &nbsp;&middot;&nbsp; waiting for the map&hellip;</div></body></html>";

        private readonly WebView2 _web = new WebView2();
        private readonly string _url;
        private string _host = "127.0.0.1";
        private int _port = 8080;
        private readonly Timer _probe = new Timer();
        private bool _probing = false;
        private bool _showingMap = false;

        public DisplayForm(string url)
        {
            _url = url;
            try { var u = new Uri(_url); _host = u.Host; _port = (u.Port > 0 ? u.Port : 8080); }
            catch { _host = "127.0.0.1"; _port = 8080; }

            Text = "P25 Map";
            ShowInTaskbar = true;   // ensure a real taskbar button (see CreateParams below)
            FormBorderStyle = FormBorderStyle.None;
            WindowState = FormWindowState.Maximized;
            BackColor = Color.Black;

            _web.Dock = DockStyle.Fill;
            _web.DefaultBackgroundColor = Color.Black;
            Controls.Add(_web);

            _probe.Interval = 1500;
            _probe.Tick += OnProbeTick;

            Load += OnLoad;
        }

        // A borderless (FormBorderStyle.None) window gets no proper taskbar button
        // by default, so minimizing it "dives" behind the taskbar with nothing to
        // click. Force a real taskbar button (WS_EX_APPWINDOW) plus a minimize box
        // (WS_MINIMIZEBOX) so Esc-minimize parks it on the taskbar and a click
        // restores it.
        protected override CreateParams CreateParams
        {
            get
            {
                CreateParams cp = base.CreateParams;
                cp.Style   |= 0x00020000;   // WS_MINIMIZEBOX
                cp.ExStyle |= 0x00040000;   // WS_EX_APPWINDOW
                return cp;
            }
        }

        private async void OnLoad(object sender, EventArgs e)
        {
            string dataDir = System.IO.Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "P25Display");
            var env = await CoreWebView2Environment.CreateAsync(null, dataDir, null);
            await _web.EnsureCoreWebView2Async(env);

            var c = _web.CoreWebView2;
            var s = c.Settings;
            s.AreDefaultContextMenusEnabled = false;   // no right-click menu
            s.AreDevToolsEnabled = false;              // no F12 dev tools
            s.IsStatusBarEnabled = false;
            s.AreBrowserAcceleratorKeysEnabled = false; // no Ctrl+F / Ctrl+P / F5 etc.
            s.IsZoomControlEnabled = false;
            s.IsPasswordAutosaveEnabled = false;
            s.IsGeneralAutofillEnabled = false;

            // Esc MINIMIZES (drops the map to the taskbar -- tap it to restore),
            // rather than killing the display. Injected into every page because the
            // WebView2 engine owns keyboard focus; the page posts "minimize" to the
            // host. Alt+F4 still closes the window outright (the real exit).
            try
            {
                await c.AddScriptToExecuteOnDocumentCreatedAsync(
                    "document.addEventListener('keydown',function(e){if(e.key==='Escape'){" +
                    "window.chrome.webview.postMessage('minimize');}});");
            }
            catch { }
            c.WebMessageReceived += (o, ev) =>
            {
                string msg = "";
                try { msg = ev.TryGetWebMessageAsString(); } catch { }
                if (msg == "minimize")
                {
                    try { BeginInvoke(new Action(delegate { WindowState = FormWindowState.Minimized; })); }
                    catch { }
                }
            };

            c.ProcessFailed += (o, ev) =>
            {
                _showingMap = false;    // engine/renderer crashed -> back to waiting + reconnect
                ShowWaiting();
            };

            ShowWaiting();
            _probe.Start();
        }

        // Every 1.5s, check (on a background thread) whether the map server's port
        // is accepting connections. Only then do we load the real map, so the
        // browser error page never appears.
        private void OnProbeTick(object sender, EventArgs e)
        {
            if (_probing) return;
            _probing = true;
            System.Threading.Tasks.Task.Run(() =>
            {
                bool up = false;
                try
                {
                    using (var client = new System.Net.Sockets.TcpClient())
                    {
                        var ar = client.BeginConnect(_host, _port, null, null);
                        up = ar.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(800));
                        if (up && client.Connected) { client.EndConnect(ar); }
                        else { up = false; }
                    }
                }
                catch { up = false; }

                try { if (IsHandleCreated) BeginInvoke(new Action(delegate { OnProbeResult(up); })); }
                catch { }
                _probing = false;
            });
        }

        private void OnProbeResult(bool up)
        {
            if (up && !_showingMap) { _showingMap = true; TryNavigate(); }
            else if (!up && _showingMap) { _showingMap = false; ShowWaiting(); }
        }

        private void ShowWaiting()
        {
            try { if (_web.CoreWebView2 != null) _web.CoreWebView2.NavigateToString(WAITING_HTML); }
            catch { }
        }

        private void TryNavigate()
        {
            try { if (_web.CoreWebView2 != null) _web.CoreWebView2.Navigate(_url); }
            catch { }
        }
    }
}
