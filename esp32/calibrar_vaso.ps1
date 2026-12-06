# 1) calibra VACIO ('v'); 2) espera a que se eche un vaso; 3) cuando el nivel sube y se estabiliza, calibra LLENO ('l')
$p = New-Object System.IO.Ports.SerialPort 'COM5', 115200
$p.ReadTimeout = 300; $p.DtrEnable = $false; $p.RtsEnable = $false; $p.Open()
$out = 'C:/sumergentes_esp32/calib_vaso.txt'; '' | Set-Content $out
function leer($seg) { $t = [Diagnostics.Stopwatch]::StartNew(); $v = @(); while ($t.Elapsed.TotalSeconds -lt $seg) { try { $l = $p.ReadLine().Trim(); if ($l -match '^[0-9.]+$') { $v += [double]$l } elseif ($l -like '#*') { "RESP $l" | Add-Content $out } } catch {} }; return $v }
Start-Sleep 1; $p.DiscardInBuffer()
$p.Write('v'); $r = leer 2
"vacio calibrado" | Add-Content $out
$ult = @(); $subio = $false; $t = [Diagnostics.Stopwatch]::StartNew()
while ($t.Elapsed.TotalSeconds -lt 150) {
  $v = leer 1
  if ($v.Count -eq 0) { continue }
  $m = ($v | Measure-Object -Average).Average
  ('{0:N0}s nivel={1:N3}' -f $t.Elapsed.TotalSeconds, $m) | Add-Content $out
  if ($m -gt 0.04) { $subio = $true }
  $ult += $m; if ($ult.Count -gt 4) { $ult = $ult[-4..-1] }
  if ($subio -and $ult.Count -eq 4 -and (($ult | Measure-Object -Maximum).Maximum - ($ult | Measure-Object -Minimum).Minimum) -lt 0.012) {
    $p.Write('l'); $null = leer 2
    ('LLENO calibrado con nivel ~{0:N3}' -f $m) | Add-Content $out
    break
  }
}
$p.Close(); 'FIN' | Add-Content $out
