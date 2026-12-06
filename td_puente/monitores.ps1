Add-Type -ReferencedAssemblies System.Windows.Forms,System.Drawing -TypeDefinition @'
using System; using System.Runtime.InteropServices; using System.Windows.Forms;
public class MM { [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  public static void Listar(){ SetProcessDPIAware(); foreach (var s in Screen.AllScreens) Console.WriteLine("{0} primario={1} fisico {2}x{3} en ({4},{5})", s.DeviceName, s.Primary, s.Bounds.Width, s.Bounds.Height, s.Bounds.X, s.Bounds.Y); } }
'@
[MM]::Listar()
