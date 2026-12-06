import struct, subprocess, shutil, os

BASE = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/presentacion/'
EXP = 'C:/td_puente/exp/'
os.chdir(EXP)
for n in ('pan.toe', 'pan.toe.dir', 'pan.toe.toc'):
	if os.path.isdir(n):
		shutil.rmtree(n)
	elif os.path.exists(n):
		os.remove(n)
shutil.copy(BASE + 'florero_pantalla.toe', 'pan.toe')
r = subprocess.run(['C:/Program Files/Derivative/TouchDesigner/bin/toeexpand.exe', 'pan.toe'], capture_output=True, text=True)
DIR = EXP + 'pan.toe.dir/project1/florero_pantalla/'

CODIGO = """import subprocess
def onStart():
	R = op('/project1/florero_pantalla')
	hay = False
	try:
		out = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-PnpDevice -PresentOnly | Where-Object { $_.FriendlyName -match 'Kinect|Xbox NUI' }).Count"], capture_output=True, text=True, timeout=10).stdout.strip()
		hay = int(out or 0) > 0
	except Exception:
		hay = False
	R.op('controles').par.Fuente = 'kinect' if hay else 'simulado'
	w = R.op('ventana')
	try:
		hay2 = len(monitors) > 1
	except Exception:
		hay2 = False
	w.par.display = 1 if hay2 else 0          # monitor externo si existe
	w.par.size = 'custom' if hay2 else 'fill'
	w.par.winw = 1920; w.par.winh = 1080; w.par.borders = False
	run("op('/project1/florero_pantalla/ventana').par.winopen.pulse()", delayFrames=150)
	return
"""
p = DIR + 'inicio.text'
b = open(p, 'rb').read()
assert b[:3] == b'2\n*', b[:8]
cab = bytearray(b[:27])
texto = CODIGO.encode('utf-8')
cab[23:27] = struct.pack('>I', len(texto))
open(p, 'wb').write(bytes(cab) + texto)

if os.path.exists('pan_nuevo.toe'):
	os.remove('pan_nuevo.toe')
shutil.move('pan.toe', 'pan_original.toe')
r = subprocess.run(['C:/Program Files/Derivative/TouchDesigner/bin/toecollapse.exe', 'pan.toe'], capture_output=True, text=True)
assert os.path.exists('pan.toe')
shutil.copy('pan.toe', BASE + 'florero_pantalla.toe')
print('ok', os.path.getsize(BASE + 'florero_pantalla.toe'))
