#!/bin/bash
# cierra dialogos de error y reabre TD con el puente
pkill -f TouchDesigner.exe 2>/dev/null; powershell -NoProfile -Command "Get-Process TouchDesigner -ErrorAction SilentlyContinue | Stop-Process -Force; Get-Process | Where-Object { \$_.ProcessName -like '*Crash*' -or \$_.ProcessName -like '*TouchDesignerCrash*' } | Stop-Process -Force" 2>/dev/null
sleep 3
powershell -NoProfile -Command "Start-Process 'C:\Program Files\Derivative\TouchDesigner\bin\TouchDesigner.exe'"
sleep 22
rm -f C:/td_puente/q_out.txt C:/td_puente/cmd.py
powershell -NoProfile -ExecutionPolicy Bypass -File C:/td_puente/teclear.ps1
sleep 5; cat C:/td_puente/q_out.txt; echo
