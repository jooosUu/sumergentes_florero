import traceback, time
try:
	exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_pantalla.py', encoding='utf-8').read())
	R = op('/project1/florero_pantalla'); L = R.op('logica').module
	f0 = absTime.frame; t0 = time.time()
	def fps():
		open('C:/td_puente/q_out.txt','w').write('fps=%.1f err=%s' % ((absTime.frame - f0) / (time.time() - t0), open('C:/td_puente/log_pantalla.txt').read()))
	run("args[0]()", fps, delayFrames=200)
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
