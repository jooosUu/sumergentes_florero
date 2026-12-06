import traceback
try:
	R = op('/project1/florero_pantalla')
	for n, f in (('florero3d', 'florero.mov'), ('florero3d_caida', 'florero_caida.mov'), ('florero3d_espiral', 'florero_espiral.mov')):
		p = R.op(n).par.file
		p.expr = "project.folder + '/render/%s'" % f; p.mode = ParMode.EXPRESSION
	ini = R.op('inicio') or R.create(executeDAT, 'inicio')
	ini.text = """import subprocess
def onStart():
	R = op('/project1/florero_pantalla')
	hay = False
	try:
		out = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-PnpDevice -PresentOnly | Where-Object { $_.FriendlyName -match 'Kinect|Xbox NUI' }).Count"], capture_output=True, text=True, timeout=10).stdout.strip()
		hay = int(out or 0) > 0
	except Exception:
		hay = False
	R.op('controles').par.Fuente = 'kinect' if hay else 'simulado'
	run("op('/project1/florero_pantalla/ventana').par.winopen.pulse()", delayFrames=150)
	return
"""
	ini.par.start = True; ini.par.active = True
	R.op('controles').par.Fuente = 'simulado'
	R.op('controles').par.Hud = False
	R.op('logica').module.S.update({'nsim': 0, 'sim_puesto': True, 'puesto': True, 'boom': -1.0, 'rep': 0.0, 'ten': 0.0, 'pos': 1.0, 'ref': None, 'var': -1})
	CMD = ("op('/project1/puente_claude').destroy(); "
	       "project.save('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/presentacion/florero_pantalla.toe')")
	run(CMD, fromOP=R, delayFrames=20)
	open('C:/td_puente/q_out.txt', 'w').write('listo para guardar | file=%s' % R.op('florero3d').par.file.eval())
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
