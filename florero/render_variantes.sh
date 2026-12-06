#!/bin/bash
B="C:/Blender/Blender 5.3 beta/blender.exe"
FF=/c/Users/juanj/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin/ffmpeg
cd C:/sumergentes_florero
for m in caida espiral; do
  rm -rf seq_$m && mkdir seq_$m
  "$B" -b florero_$m.blend -o C:/sumergentes_florero/seq_$m/f_#### -a > render_$m.log 2>&1
  "$FF" -y -loglevel error -framerate 30 -i seq_$m/f_%04d.png -c:v hap -format hap_alpha -chunks 4 "G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/render/florero_$m.mov"
  echo "$m listo" >> render_variantes.done
done
