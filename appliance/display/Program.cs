// P25 Display -- a minimal WebView2 host for the appliance's own screen.
//
// Purpose: show ONLY the local map (http://127.0.0.1:8080/) full-screen, with
// none of a browser's application layer -- no tabs, no address bar, no history,
// no session-restore, no update UI. It reuses the proven Chromium engine
// (WebView2, already present on Windows 11) inside a window we fully control.
//
// Reliability (the whole point):
//   * waits for the map server -- if :8080 isn't up yet, it retries every 2s
//     until the page loads, so launch order never matters.
//   * if the rendering engine ever crashes, it reloads itself.
//   * borderless, maximized, black background, no browser accelerator keys.
//
// Esc closes it (handy while testing; the box isn't locked down by request).
// Optional first argument overrides the URL (default http://127.0.0.1:8080/).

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
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            string url = (args.Length > 0 && args[0].Length > 0) ? args[0] : "http://127.0.0.1:8080/";
            Application.Run(new DisplayForm(url));
        }
    }

    public class DisplayForm : Form
    {
        private readonly WebView2 _web = new WebView2();
        private readonly string _url;
        private readonly Timer _retry = new Timer();
        private bool _loaded = false;

        public DisplayForm(string url)
        {
            _url = url;
            Text = "P25 Map";
            FormBorderStyle = FormBorderStyle.None;
            WindowState = FormWindowState.Maximized;
            BackColor = Color.Black;
            KeyPreview = true;
            KeyDown += OnKeyDown;

            _web.Dock = DockStyle.Fill;
            _web.DefaultBackgroundColor = Color.Black;
            Controls.Add(_web);

            _retry.Interval = 2000;
            _retry.Tick += (s, e) => { if (!_loaded) TryNavigate(); };

            Load += OnLoad;
        }

        private void OnKeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Escape) Close();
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

            c.NavigationCompleted += (o, ev) =>
            {
                if (ev.IsSuccess) { _loaded = true; _retry.Stop(); }
                else { _loaded = false; _retry.Start(); }   // server not up yet -> keep trying
            };
            c.ProcessFailed += (o, ev) =>
            {
                _loaded = false;     // engine/renderer crashed -> reload
                TryNavigate();
                _retry.Start();
            };

            TryNavigate();
            _retry.Start();
        }

        private void TryNavigate()
        {
            try
            {
                if (_web.CoreWebView2 != null) _web.CoreWebView2.Navigate(_url);
            }
            catch { /* ignore; the retry timer will try again */ }
        }
    }
}
