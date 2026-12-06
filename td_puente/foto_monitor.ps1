Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Runtime.InteropServices;
public class FM { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public static void Foto(int x, int y, int w, int h, string f){ SetProcessDPIAware(); var b=new Bitmap(w,h); using(var g=Graphics.FromImage(b)){ g.CopyFromScreen(x,y,0,0,new Size(w,h)); } b.Save(f); } }
'@
[FM]::Foto(1700, 0, 2800, 1100, 'C:/td_puente/monitor_externo.png')
