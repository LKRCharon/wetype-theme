using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using Microsoft.Win32;

namespace WeTypeTheme {
    public sealed class Theme {
        public readonly int Primary, Accent, DarkAccent, Highlight, PaleBackground;
        public Theme(int primary, int accent, int darkAccent, int highlight, int paleBackground) {
            Primary = primary;
            Accent = accent;
            DarkAccent = darkAccent;
            Highlight = highlight;
            PaleBackground = paleBackground;
        }

        static int Mix(int rgb, int end, int percent) {
            int result = 0;
            for (int shift = 0; shift <= 16; shift += 8) {
                int channel = (rgb >> shift) & 255;
                result |= ((channel*(100-percent) + end*percent + 50)/100) << shift;
            }
            return result;
        }

        static double Linear(int channel) {
            double v = (channel & 255)/255.0;
            return v <= 0.04045 ? v/12.92 : Math.Pow((v+0.055)/1.055,2.4);
        }
        public static double Luminance(int rgb) {
            return .2126*Linear(rgb >> 16) + .7152*Linear(rgb >> 8) + .0722*Linear(rgb);
        }
        // Move along the same hue toward black or white. Preserve in-range accents.
        static int Fit(int rgb, double low, double high) {
            double value = Luminance(rgb);
            if (value >= low && value <= high) return rgb;
            for (int i=1; i<=100; i++) {
                int candidate = Mix(rgb, value > high ? 0 : 255, i);
                double l = Luminance(candidate);
                if (l >= low && l <= high) return candidate;
            }
            throw new InvalidOperationException("Cannot fit accent contrast");
        }
        public static Theme FromAccent(int rgb) {
            int primary = Fit(rgb, .125, .182);
            int dark = Fit(rgb, .148, .168);
            return new Theme(primary, rgb, dark, Mix(primary,255,44), Mix(primary,255,92));
        }
        public int TransparencyKeyRgb() {
            int key = 0xff00ff;
            while (key == Primary || key == Accent || key == DarkAccent) key--;
            return key;
        }
    }

    public static class Palette {
        public static int Accent(int abgr) {
            return ((abgr & 255) << 16) | (abgr & 0xff00) | ((abgr >> 16) & 255);
        }

        // Render only the original green fill. Text and unrelated pixels remain transparent.
        public static int Mask(int[] pixels, Theme colors, int clear) {
            int count = 0;
            for (int i = 0; i < pixels.Length; i++) {
                int rgb = pixels[i] & 0xffffff;
                bool match = rgb == 0x23C891 || rgb == 0x00B176 || rgb == 0x00A86F;
                pixels[i] = !match ? clear : rgb == 0x00A86F ? colors.DarkAccent
                    : rgb == 0x23C891 ? colors.Accent : colors.Primary;
                if (match) count++;
            }
            return count;
        }
    }

    sealed class Overlay : Form {
        delegate bool Visit(IntPtr window, IntPtr state);
        [StructLayout(LayoutKind.Sequential)]
        struct Rect { public int Left, Top, Right, Bottom; }
        [DllImport("user32.dll")] static extern bool EnumWindows(Visit visit, IntPtr state);
        [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr window);
        [DllImport("user32.dll")] static extern bool IsHungAppWindow(IntPtr window);
        [DllImport("user32.dll")] static extern bool IsIconic(IntPtr window);
        [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window, out Rect rect);
        [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out int pid);
        [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr window, IntPtr dc, uint flags);
        [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point p);
        [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr window, uint flags);
        [DllImport("user32.dll")] static extern bool SetProcessDpiAwarenessContext(IntPtr context);

        readonly Timer timer = new Timer();
        readonly string theme;
        readonly Dictionary<int, Process> trusted = new Dictionary<int, Process>();
        readonly HashSet<string> rejected = new HashSet<string>();
        readonly int session = Process.GetCurrentProcess().SessionId;
        DateTime nextScan;
        Theme colors;
        bool reported;

        public Overlay(string name, Theme color) {
            theme = name;
            colors = color;
            FormBorderStyle = FormBorderStyle.None;
            ShowInTaskbar = false;
            StartPosition = FormStartPosition.Manual;
            TopMost = true;
            BackColor = TransparencyKey = Color.Magenta;
            DoubleBuffered = true;
            timer.Interval = 80;
            timer.Tick += delegate {
                try { RefreshMask(); }
                catch (Exception ex) { Hide(); Warn(ex.Message); }
            };
            timer.Start();
        }
        protected override bool ShowWithoutActivation { get { return true; } }
        protected override CreateParams CreateParams {
            get {
                CreateParams p = base.CreateParams;
                // Layered, click-through, no activation, excluded from Alt-Tab.
                p.ExStyle |= 0x80000 | 0x20 | 0x08000000 | 0x80;
                return p;
            }
        }
        void Warn(string message) {
            if (!reported) Console.Error.WriteLine(message);
            reported = true;
        }
        static bool SignedRenderer(string path) {
            if (!String.Equals(Path.GetFileName(path), "wetype_renderer.exe", StringComparison.OrdinalIgnoreCase)) return false;
            var start = new ProcessStartInfo {
                FileName = Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe"),
                Arguments = "-NoProfile -NonInteractive -Command \"$s=Get-AuthenticodeSignature -LiteralPath $env:WETYPE_CHECK_FILE; if ($s.Status -eq 'Valid' -and $s.SignerCertificate.Subject -match '(?i)(?:^|, )O=(?:Shenzhen )?Tencent (?:Technology [(]Shenzhen[)]|Computer Systems) Company Limited(?:,|$)') {exit 0}; exit 1\"",
                UseShellExecute = false, CreateNoWindow = true
            };
            start.EnvironmentVariables["WETYPE_CHECK_FILE"] = path;
            using (Process check = Process.Start(start)) {
                if (!check.WaitForExit(8000)) { check.Kill(); return false; }
                return check.ExitCode == 0;
            }
        }
        void Scan() {
            foreach (int id in new List<int>(trusted.Keys)) {
                if (!trusted[id].HasExited) continue;
                trusted[id].Dispose();
                trusted.Remove(id);
            }
            foreach (Process p in Process.GetProcessesByName("wetype_renderer")) {
                bool keep = false;
                try {
                    if (p.SessionId != session || trusted.ContainsKey(p.Id)) continue;
                    string key = p.Id + "-" + p.StartTime.Ticks;
                    if (rejected.Contains(key)) continue;
                    Hide();
                    if (!SignedRenderer(p.MainModule.FileName) || p.HasExited) {
                        rejected.Add(key);
                        Warn("Renderer signature could not be verified. Keeping original colors.");
                        continue;
                    }
                    trusted.Add(p.Id, p);
                    keep = true;
                    Console.WriteLine("Verified WeType renderer. Waiting for a candidate window.");
                } catch (Exception ex) { Warn(ex.Message); }
                finally { if (!keep) p.Dispose(); }
            }
            if (theme == "systemAccent") {
                object value = Registry.GetValue(@"HKEY_CURRENT_USER\Software\Microsoft\Windows\DWM", "AccentColor", null);
                if (!(value is int)) { colors = null; Warn("No Windows accent available."); }
                else colors = Theme.FromAccent(Palette.Accent((int)value));
            }
        }
        void RefreshMask() {
            if (DateTime.UtcNow >= nextScan) {
                Scan();
                nextScan = DateTime.UtcNow.AddSeconds(2);
            }
            if (trusted.Count == 0 || colors == null) { Hide(); return; }
            bool shown = false;
            Exception failure = null;
            EnumWindows(delegate(IntPtr h, IntPtr unused) {
                try {
                    int pid;
                    GetWindowThreadProcessId(h, out pid);
                    Process p;
                    if (!trusted.TryGetValue(pid, out p) || p.HasExited || !IsWindowVisible(h) || IsIconic(h) || IsHungAppWindow(h)) return true;
                    Rect r;
                    if (!GetWindowRect(h, out r)) return true;
                    var rect = Rectangle.FromLTRB(r.Left, r.Top, r.Right, r.Bottom);
                    if (rect.Height < 18 || rect.Height > 340 || rect.Width < 50 || rect.Width > 2800 || rect.Width < rect.Height) return true;
                    IntPtr hit = GetAncestor(WindowFromPoint(new Point(rect.Left+rect.Width/2,rect.Top+rect.Height/2)), 2);
                    if (hit != h && hit != Handle) return true;
                    shown = DrawWindow(h, rect);
                    return !shown;
                } catch (Exception ex) { failure = ex; return false; }
            }, IntPtr.Zero);
            if (!shown) Hide();
            if (failure != null) Warn(failure.Message);
        }
        internal bool DrawWindow(IntPtr h, Rectangle rect) {
            int w = rect.Width, height = rect.Height;
            var bitmap = new Bitmap(w, height, PixelFormat.Format32bppRgb);
            try {
                using (Graphics g = Graphics.FromImage(bitmap)) {
                    IntPtr dc = g.GetHdc();
                    try { if (!PrintWindow(h, dc, 2)) return false; }
                    finally { g.ReleaseHdc(dc); }
                }
                int clear = colors.TransparencyKeyRgb();
                int[] pixels = new int[w*height];
                var data = bitmap.LockBits(new Rectangle(0,0,w,height), ImageLockMode.ReadWrite, PixelFormat.Format32bppRgb);
                try {
                    Marshal.Copy(data.Scan0, pixels, 0, pixels.Length);
                    if (Palette.Mask(pixels, colors, clear) < 24) return false;
                    Marshal.Copy(pixels, 0, data.Scan0, pixels.Length);
                } finally { bitmap.UnlockBits(data); }
                TransparencyKey = Color.FromArgb(clear >> 16, (clear >> 8)&255, clear&255);
                Bounds = rect;
                Image previous = BackgroundImage;
                BackgroundImage = bitmap;
                bitmap = null;
                if (previous != null) previous.Dispose();
                if (!Visible) Show();
                return true;
            } finally { if (bitmap != null) bitmap.Dispose(); }
        }
        protected override void Dispose(bool disposing) {
            if (disposing) {
                timer.Dispose();
                foreach (Process p in trusted.Values) p.Dispose();
                if (BackgroundImage != null) BackgroundImage.Dispose();
            }
            base.Dispose(disposing);
        }
        [STAThread]
        public static int Main(string[] args) {
            string mode = args.Length == 0 ? "systemAccent" : args[0];
            if (args.Length > 1 || (mode != "systemAccent" && !Shared.Colors.ContainsKey(mode))) {
                Console.WriteLine("wetype-theme.exe [systemAccent|" + String.Join("|", Shared.Colors.Keys) + "]");
                return mode == "--help" ? 0 : 2;
            }
            bool first;
            using (var mutex = new System.Threading.Mutex(true, @"Local\WeTypeThemeOverlay", out first)) {
                if (!first) { Console.Error.WriteLine("Close the existing overlay first."); return 1; }
                if (mode == "wechatGreen") { Console.WriteLine("Original WeType colors. No overlay needed."); return 0; }
                SetProcessDpiAwarenessContext(new IntPtr(-4));
                Application.EnableVisualStyles();
                Console.WriteLine("Experimental overlay: " + mode + ". Close this console or press Ctrl+C to stop.");
                using (var form = new Overlay(mode, mode == "systemAccent" ? null : Shared.Colors[mode])) {
                    IntPtr handle = form.Handle;
                    Console.CancelKeyPress += delegate(object sender, ConsoleCancelEventArgs e) {
                        e.Cancel = true;
                        form.BeginInvoke(new Action(Application.Exit));
                    };
                    Application.Run();
                }
            }
            return 0;
        }
    }
}
