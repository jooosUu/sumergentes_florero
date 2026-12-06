Add-Type -TypeDefinition @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WZ {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(int f, int x, int y, int d, int e);
  public struct RECT { public int L,T,R,B; }
  public static List<IntPtr> Save(int pid){ var l=new List<IntPtr>(); EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); var s=new StringBuilder(64); GetWindowText(h,s,64); if(p==pid && IsWindowVisible(h) && s.ToString().StartsWith("Save")) l.Add(h); return true;}, IntPtr.Zero); return l; }
}
'@
[WZ]::SetProcessDPIAware() | Out-Null
$p = Get-Process TouchDesigner | Select-Object -First 1
foreach ($h in [WZ]::Save($p.Id)) {
  [WZ]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 400
  if ([WZ]::GetForegroundWindow() -ne $h) { 'no pude enfocar'; continue }
  $r = New-Object WZ+RECT; [WZ]::GetWindowRect($h, [ref]$r) | Out-Null
  $x = $r.L + 735; $y = $r.T + 120
  [WZ]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 150
  [WZ]::mouse_event(2,0,0,0,0); [WZ]::mouse_event(4,0,0,0,0)
  "clic en $x,$y"; Start-Sleep -Milliseconds 2500
}
'quedan: ' + ([WZ]::Save($p.Id)).Count
