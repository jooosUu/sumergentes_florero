$w=New-Object -ComObject WScript.Shell
$p=Get-Process TouchDesigner | Select-Object -First 1
$w.AppActivate($p.Id) | Out-Null; Start-Sleep -Milliseconds 800
$w.SendKeys("exec{(}open{(}'C:/td_puente/g2.py', encoding='utf-8'{)}.read{(}{)}{)}{ENTER}")
