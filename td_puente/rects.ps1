Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class RR {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public struct RECT { public int L,T,R,B; }
  public static List<string> Todas(int pid){ var l=new List<string>(); EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); if(p==pid && IsWindowVisible(h)){ var s=new StringBuilder(200); GetWindowText(h,s,200); RECT r; GetWindowRect(h,out r); l.Add(String.Format("{0} -> ({1},{2}) {3}x{4}", s.ToString().Substring(0, Math.Min(40, s.Length)), r.L, r.T, r.R-r.L, r.B-r.T)); } return true;}, IntPtr.Zero); return l; }
}
'@
[RR]::SetProcessDPIAware() | Out-Null
$p = Get-Process TouchDesigner | Select-Object -First 1
[RR]::Todas($p.Id)
