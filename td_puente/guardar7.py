import traceback
DEST = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/florero_arbol.toe'
R = op('/project1/florero_arbol')
R.op('controles').par.Congelar = False
R.op('controles').par.Usarserial = True
try:
	project.save(DEST)
	msg = 'guardado1 ok'
except Exception:
	msg = 'guardado1 ERROR ' + traceback.format_exc()
def _limpiar():
	try:
		op('/project1/puente_claude').destroy()
		project.save(DEST)
		R.op('ventana').par.winopen.pulse()
	except Exception:
		open('C:/td_puente/err_guardar.txt', 'w').write(traceback.format_exc())
run("args[0]()", _limpiar, delayFrames=10)
open('C:/td_puente/q_out.txt', 'w').write(msg)
