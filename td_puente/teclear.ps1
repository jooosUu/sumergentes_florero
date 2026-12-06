Add-Type -TypeDefinition @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class FG3 {
  public delegate bool EP(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EP f, IntPtr l);
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, int f, int e);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  public static IntPtr Principal(int pid){ IntPtr r = IntPtr.Zero; EnumWindows((h,x)=>{int p; GetWindowThreadProcessId(h,out p); var s=new StringBuilder(300); GetWindowText(h,s,300); if(p==pid && IsWindowVisible(h) && s.ToString().StartsWith("TouchDesigner 2025")) { r=h; return false; } return true;}, IntPtr.Zero); return r; }
}
'@
$p = Get-Process TouchDesigner -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { Write-Output 'TD no esta abierto: no tecleo nada'; exit 1 }
$h = [FG3]::Principal($p.Id)
if ($h -eq [IntPtr]::Zero) { Write-Output 'sin ventana principal: no tecleo nada'; exit 1 }
[FG3]::ShowWindow($h, 9) | Out-Null
[FG3]::keybd_event(0x12, 0, 0, 0); [FG3]::keybd_event(0x12, 0, 2, 0)
[FG3]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 700
if ([FG3]::GetForegroundWindow() -ne $h) { Write-Output 'la ventana principal no quedo al frente: no tecleo nada'; exit 1 }
$w = New-Object -ComObject WScript.Shell
$w.SendKeys("%t"); Start-Sleep -Milliseconds 1500
$fp = 0; [FG3]::GetWindowThreadProcessId([FG3]::GetForegroundWindow(), [ref]$fp) | Out-Null
if ($fp -ne $p.Id) { Write-Output 'la ventana activa no es TD: no tecleo nada'; exit 1 }
$w.SendKeys("exec{(}open{(}'C:/td_puente/puente.py'{)}.read{(}{)}{)}{ENTER}")
