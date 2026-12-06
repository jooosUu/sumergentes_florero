param($x, $y)
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class M3{[DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); [DllImport("user32.dll")] public static extern bool SetCursorPos(int x,int y); [DllImport("user32.dll")] public static extern void mouse_event(int f,int x,int y,int d,int e);}'
[M3]::SetProcessDPIAware() | Out-Null
[M3]::SetCursorPos($x, $y); Start-Sleep -Milliseconds 200
[M3]::mouse_event(2,0,0,0,0); Start-Sleep -Milliseconds 60; [M3]::mouse_event(4,0,0,0,0)
