Add-Type -ReferencedAssemblies System.Drawing,System.Windows.Forms -TypeDefinition @'
using System; using System.Text; using System.Drawing; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WM2 {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool rp);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public struct RECT { public int L,T,R,B; }
  public static List<IntPtr> Save(int pid){ var l=new List<IntPtr>(); EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); var s=new StringBuilder(64); GetWindowText(h,s,64); if(p==pid && IsWindowVisible(h) && s.ToString().StartsWith("Save")) l.Add(h); return true;}, IntPtr.Zero); return l; }
}
'@
[WM2]::SetProcessDPIAware() | Out-Null
$p = Get-Process TouchDesigner | Select-Object -First 1
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
"pantalla: $($scr.Width)x$($scr.Height)"
$i = 0
foreach ($h in [WM2]::Save($p.Id)) {
  $r = New-Object WM2+RECT; [WM2]::GetWindowRect($h, [ref]$r) | Out-Null
  "antes: $($r.L),$($r.T) $($r.R - $r.L)x$($r.B - $r.T)"
  [WM2]::ShowWindow($h, 9) | Out-Null
  [WM2]::MoveWindow($h, 300 + $i * 30, 300 + $i * 30, 880, 165, $true) | Out-Null
  [WM2]::GetWindowRect($h, [ref]$r) | Out-Null
  "despues: $($r.L),$($r.T)"
  $i++
}
