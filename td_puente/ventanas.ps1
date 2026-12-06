Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WW {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public struct RECT { public int L,T,R,B; }
  public static List<IntPtr> De(int pid){ var l=new List<IntPtr>(); EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); if(p==pid && IsWindowVisible(h)) l.Add(h); return true;}, IntPtr.Zero); return l; }
  public static string T(IntPtr h){ var s=new StringBuilder(300); GetWindowText(h,s,300); return s.ToString(); }
  public static void Cap(IntPtr h, string f){ RECT r; GetWindowRect(h,out r); var b=new Bitmap(Math.Max(1,r.R-r.L),Math.Max(1,r.B-r.T)); using(var g=Graphics.FromImage(b)){var dc=g.GetHdc(); PrintWindow(h,dc,2); g.ReleaseHdc(dc);} b.Save(f); }
}
'@
[WW]::SetProcessDPIAware() | Out-Null
$p = Get-Process TouchDesigner | Select-Object -First 1
$i = 0
foreach ($h in [WW]::De($p.Id)) { $t = [WW]::T($h); "$i : $t"; [WW]::Cap($h, "C:/td_puente/win_$i.png"); $i++ }
