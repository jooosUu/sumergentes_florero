import traceback
try:
	m = op('/project1/florero_manos')
	if m:
		m.op('controles').par.Fuente = 'simulado'
		m.op('kinect_color').par.active = False
		m.allowCooking = False
	exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_ojos.py', encoding='utf-8').read())
	R = op('/project1/florero_ojos')
	L = R.op('logica').module
	orig = L.heads_sim
	PASOS = [('o_b', 1, 0, 0, 200), ('o_c', 3, 0, 0, 200), ('o_d', 5, 1, 0, 150), ('o_e', 6, 1, 0, 400)]
	def paso(i):
		if i > 0:
			R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
			e = R.op('estado'); open('C:/td_puente/o_log.txt', 'a').write('%s pers=%.1f ten=%.2f boom=%.2f etapa=%d rep=%.2f\n' % (PASOS[i-1][0], e['personas'], e['tension'], e['boom'], e['etapa'], e['rep']))
		if i >= len(PASOS):
			open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_ojos.txt').read() + ' | glsl warn=' + str(R.op('ojos').warnings()) + ' err=' + str(R.op('ojos').errors())); return
		n, p, ag, ac, esp = PASOS[i]
		L.S['nsim'] = p
		L.heads_sim = lambda t, ns, a, b, ag=ag, ac=ac: orig(t, ns, 1.0 if ag else 0.1, 1.0 if ac else 0.0)
		run("args[0](args[1])", paso, i + 1, delayFrames=esp)
	open('C:/td_puente/o_log.txt', 'w').write('')
	paso(0)
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
