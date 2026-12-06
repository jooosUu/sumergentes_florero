Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public class FG4 {
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p);
}
'@
$p = Get-Process TouchDesigner -ErrorAction SilentlyContinue | Select-Object -First 1
$fp = 0; [FG4]::GetWindowThreadProcessId([FG4]::GetForegroundWindow(), [ref]$fp) | Out-Null
if ($fp -eq $p.Id) { (New-Object -ComObject WScript.Shell).SendKeys('{ESC}'); 'ESC enviado a TD' } else { 'el primer plano no es TD' }
