using System;
using System.Drawing;
using System.Windows.Forms;
using System.Runtime.InteropServices;
namespace WeTypeTheme {
    static class Tests {
        [DllImport("user32.dll")] static extern IntPtr WindowFromPoint(Point point);
        static void Check(bool pass, string name) {
            if (!pass) throw new Exception(name);
            Console.WriteLine("PASS " + name);
        }
        [STAThread]
        public static void Main() {
            Check(Palette.Accent(unchecked((int)0xffd47800)) == 0x0078d4, "Windows ABGR");
            int[] data = {0x00b176,0x00a86f,0x23c891,0xffffff,0x151515};
            Check(Palette.Mask(data,Shared.Colors["rosePink"],0xff00ff)==3 && data[0]==0xd92d70 && data[1]==0xb71d56 && data[3]==0xff00ff && data[4]==0xff00ff,"two appearances and neutral pixels");
            foreach (var pair in Shared.Colors) {
                var pixels = new int[]{0x00b176, 0x00a86f, 0xffffff, 0x23c891};
                Palette.Mask(pixels,pair.Value,0xff00ff);
                Check(pixels[0]==pair.Value.Primary && pixels[1]==pair.Value.DarkAccent && pixels[2]==0xff00ff && pixels[3]==pair.Value.Accent,pair.Key);
            }
            var green = Shared.Colors["wechatGreen"];
            Check(green.Primary==0x00B176 && green.Accent==0x23C891 && green.DarkAccent==0x00A86F
                && green.Highlight==0x2AE59F && green.PaleBackground==0xE8F7F0,"five original roles");
            for (int rgb=0; rgb<=0xffffff; rgb+=0x101) {
                var t = Theme.FromAccent(rgb);
                if (t.Accent != rgb || t.TransparencyKeyRgb()==rgb ||
                    Theme.Luminance(t.Highlight) >= Theme.Luminance(t.PaleBackground))
                    throw new Exception("Dynamic roles");
                foreach (int fill in new int[]{t.Primary,t.DarkAccent}) {
                    double l = Theme.Luminance(fill);
                    if (1.05/(l+.05)<4.5 || (l+.05)/(Theme.Luminance(0x151515)+.05)<3)
                        throw new Exception("Contrast");
                }
            }
            Check(Theme.FromAccent(0xffffff).Primary!=0xffffff &&
                  Theme.FromAccent(0xff00ff).TransparencyKeyRgb()!=0xff00ff,"dynamic accent extremes");
            using (var source = new Form())
            using (var overlay = new Overlay("macBlue",Shared.Colors["macBlue"])) {
                source.FormBorderStyle=FormBorderStyle.None;
                source.StartPosition=FormStartPosition.Manual;
                source.Bounds=new Rectangle(50,50,400,60);
                source.BackColor=Color.FromArgb(0,177,118);
                source.Show();
                source.Refresh();
                Check(overlay.DrawWindow(source.Handle,source.Bounds),"PrintWindow on simulated candidate");
                overlay.Refresh();
                Check(((Bitmap)overlay.BackgroundImage).GetPixel(100,20).ToArgb()==Color.FromArgb(0,122,255).ToArgb(),"blue fill");
                Check(WindowFromPoint(new Point(150,70))==source.Handle,"click-through");
                source.BackColor=Color.White;
                source.Refresh();
                Check(!overlay.DrawWindow(source.Handle,source.Bounds),"ignore unrelated colors");
            }
        }
    }
}
