import traceback
try:
	R = op('/project1/florero_arbol')
	c = R.op('controles')
	R.par.Carpeta.expr = "project.folder"; R.par.Carpeta.mode = ParMode.EXPRESSION
	ini = R.op('inicio') or R.create(executeDAT, 'inicio')
	ini.text = """def onStart():
	R = op('/project1/florero_arbol')
	run("op('/project1/florero_arbol/ventana').par.winopen.pulse()", delayFrames=150)
	return
"""
	ini.par.start = True; ini.par.active = True
	c.par.Puerto = 'COM5'; c.par.Usarserial = True; c.par.Hud = False
	R.op('logica').module.S.update({'sim': 0.0, 'fase': 'crece', 'sobre': 0.0, 'dano': 0.0, 'encoge': 0.0, 'quieto': 0.0, 'grande_t': 0.0})
	R.op('estado').par.value8 = 0; R.op('estado').par.value0 = 0; R.op('estado').par.value5 = 0
	CMD = ("op('/project1/puente_claude').destroy(); "
	       "project.save('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/presentacion/florero_arbol.toe')")
	run(CMD, fromOP=R, delayFrames=20)
	open('C:/td_puente/q_out.txt', 'w').write('arbol: carpeta=%s file=%s' % (R.par.Carpeta.eval(), R.op('arbol').par.file.eval()))
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
