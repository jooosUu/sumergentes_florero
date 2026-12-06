import struct, subprocess, shutil, os, zipfile, glob

BASE = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/'
EXP = 'C:/td_puente/exp/'
DIR = EXP + 'arbol.toe.dir/project1/florero_arbol/'

CODIGO = """import glob, sys
def onStart():
	R = op('/project1/florero_arbol')
	w = op('/project1/florero_arbol/ventana')
	try:
		hay2 = len(monitors) > 1
	except Exception:
		hay2 = False
	w.par.display = 1 if hay2 else 0          # monitor externo si existe
	w.par.size = 'custom' if hay2 else 'fill'
	w.par.winw = 1920; w.par.winh = 1080; w.par.borders = False
	if sys.platform == 'darwin':              # Mac: la ESP32 aparece como /dev/cu.usbserial-... (o SLAB / wchusbserial / usbmodem)
		cand = sorted(glob.glob('/dev/cu.usbserial*') + glob.glob('/dev/cu.SLAB_USBtoUART*') + glob.glob('/dev/cu.wchusbserial*') + glob.glob('/dev/cu.usbmodem*'))
		if cand:
			R.op('controles').par.Puerto = cand[0]
	run("op('/project1/florero_arbol/ventana').par.winopen.pulse()", delayFrames=150)
	return
"""

# 1) reescribir el DAT 'inicio' conservando el encabezado binario (6 enteros big-endian: ..., largo del texto)
p = DIR + 'inicio.text'
b = open(p, 'rb').read()
assert b[:3] == b'2\n*', 'encabezado inesperado'
cab = bytearray(b[:3 + 24])
texto = CODIGO.encode('utf-8')
cab[3 + 20:3 + 24] = struct.pack('>I', len(texto))
open(p, 'wb').write(bytes(cab) + texto)

# 2) colapsar a un .toe nuevo
os.chdir(EXP)
if os.path.exists('arbol.toe'):
	os.remove('arbol.toe')
r = subprocess.run(['C:/Program Files/Derivative/TouchDesigner/bin/toecollapse.exe', 'arbol.toe'], capture_output=True, text=True)
print(r.stdout.strip()[-200:], r.stderr.strip()[-200:])
assert os.path.exists('arbol.toe')

# 3) carpeta para la Mac
SAL = BASE + 'presentacion_mac/'
if os.path.exists(SAL):
	shutil.rmtree(SAL)
os.makedirs(SAL + 'render')
shutil.copy(EXP + 'arbol.toe', SAL + 'florero_arbol.toe')
for f in ('arbol.mov', 'tracking.json'):
	shutil.copy(BASE + 'render/' + f, SAL + 'render/' + f)
shutil.copytree(BASE + 'render/arbol', SAL + 'render/arbol_png')           # respaldo por si el video HAP no abre
print('listo', os.listdir(SAL))
