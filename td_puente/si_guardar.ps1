Add-Type -TypeDefinition @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class WY {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public static List<IntPtr> Save(int pid){ var l=new List<IntPtr>(); EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); var s=new StringBuilder(64); GetWindowText(h,s,64); if(p==pid && IsWindowVisible(h) && s.ToString().StartsWith("Save")) l.Add(h); return true;}, IntPtr.Zero); return l; }
}
'@
$w = New-Object -ComObject WScript.Shell
$p = Get-Process TouchDesigner | Select-Object -First 1
foreach ($h in [WY]::Save($p.Id)) {
  [WY]::SetForegroundWindow($h) | Out-Null; Start-Sleep -Milliseconds 500
  if ([WY]::GetForegroundWindow() -eq $h) { $w.SendKeys('{ENTER}'); 'Yes enviado'; Start-Sleep -Milliseconds 1500 } else { 'no pude enfocar el dialogo' }
}
'quedan: ' + ([WY]::Save($p.Id)).Count
