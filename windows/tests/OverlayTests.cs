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
            Check(Palette.Mask(data,Shared.Pink,0xff00ff)==3 && data[0]==0xd92d70 && data[3]==0xff00ff && data[4]==0xff00ff,"two appearances and neutral pixels");
            using (var source = new Form())
            using (var overlay = new Overlay("macBlue",Shared.Blue)) {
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
