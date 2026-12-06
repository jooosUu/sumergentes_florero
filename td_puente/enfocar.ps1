Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public class FG {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, int f, int e);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
'@
$p = Get-Process TouchDesigner -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { 'sin ventana'; exit 1 }
[FG]::ShowWindow($p.MainWindowHandle, 9) | Out-Null
[FG]::keybd_event(0x12, 0, 0, 0); [FG]::keybd_event(0x12, 0, 2, 0)
[FG]::SetForegroundWindow($p.MainWindowHandle) | Out-Null
Start-Sleep -Milliseconds 600
if ([FG]::GetForegroundWindow() -eq $p.MainWindowHandle) { 'TD al frente' } else { 'no se pudo' }
