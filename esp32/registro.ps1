# Graba el nivel (C:/sumergentes_esp32/registro.csv). Si aparece lleno.flag, manda 'l' (calibrar lleno) y termina.
$p = New-Object System.IO.Ports.SerialPort 'COM5', 115200
$p.ReadTimeout = 500; $p.DtrEnable = $false; $p.RtsEnable = $false; $p.Open()
$out = 'C:/sumergentes_esp32/registro.csv'; 'seg,nivel' | Set-Content $out
$flag = 'C:/sumergentes_esp32/lleno.flag'; Remove-Item $flag -ErrorAction SilentlyContinue
$t = [Diagnostics.Stopwatch]::StartNew(); $n = 0
while ($t.Elapsed.TotalMinutes -lt 15) {
  try { $l = $p.ReadLine().Trim() } catch { continue }
  $n++
  if ($n % 5 -eq 0) { ('{0:N1},{1}' -f $t.Elapsed.TotalSeconds, $l) | Add-Content $out }
  if (Test-Path $flag) {
    $p.Write('l'); $fin = [Diagnostics.Stopwatch]::StartNew()
    while ($fin.ElapsedMilliseconds -lt 2000) { try { $r = $p.ReadLine().Trim(); if ($r -like '#*') { "RESPUESTA $r" | Add-Content $out } } catch {} }
    break
  }
}
$p.Close(); 'FIN' | Add-Content $out
