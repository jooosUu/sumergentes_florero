import traceback
try:
	exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_pantalla.py', encoding='utf-8').read())
	R = op('/project1/florero_pantalla'); L = R.op('logica').module
	def set_(nsim, puesto): L.S['nsim'] = nsim; L.S['sim_puesto'] = puesto
	PASOS = [('q_a', 0, True, 120), ('q_b', 3, True, 300), ('q_c', 3, False, 100), ('q_d', 3, False, 40), ('q_e', 3, False, 60), ('q_f', 1, True, 150), ('q_g', 1, True, 200), ('q_h', 1, True, 400)]
	def paso(i):
		if i > 0:
			R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
			e = R.op('estado'); open('C:/td_puente/q_log.txt', 'a').write('%s ten=%.2f boom=%.2f pos=%.0f rep=%.2f\n' % (PASOS[i-1][0], e['tension'], e['boom'], e['pos'], e['rep']))
		if i >= len(PASOS):
			v = R.op('florero3d')
			open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_pantalla.txt').read() + ' video=%dx%d n=%s err=%s glsl=%s' % (v.width, v.height, getattr(v, 'numImages', '?'), v.errors(), R.op('ojos').errors())); return
		n, ns, pu, esp = PASOS[i]
		set_(ns, pu)
		run("args[0](args[1])", paso, i + 1, delayFrames=esp)
	open('C:/td_puente/q_log.txt', 'w').write('')
	paso(0)
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
