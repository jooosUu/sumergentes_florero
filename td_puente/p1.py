import traceback
try:
	for nme in ('florero_ojos', 'florero_manos'):
		o = op('/project1/' + nme)
		if o: o.allowCooking = False
	exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_pantalla.py', encoding='utf-8').read())
	R = op('/project1/florero_pantalla'); L = R.op('logica').module
	def set_(nsim, puesto): L.S['nsim'] = nsim; L.S['sim_puesto'] = puesto
	PASOS = [('p_a', 0, True, 60), ('p_b', 1, True, 200), ('p_c', 3, True, 260), ('p_d', 3, False, 90), ('p_e', 3, False, 50), ('p_f', 3, False, 120), ('p_g', 1, True, 200), ('p_h', 1, True, 300)]
	def paso(i):
		if i > 0:
			R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
			e = R.op('estado'); open('C:/td_puente/p_log.txt', 'a').write('%s ten=%.2f boom=%.2f rep=%.2f puesto=%s\n' % (PASOS[i-1][0], e['tension'], e['boom'], e['rep'], L.S['puesto']))
		if i >= len(PASOS):
			open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_pantalla.txt').read() + ' glsl=' + str(R.op('ojos').errors()) + str(R.op('ojos').warnings())); return
		n, ns, pu, esp = PASOS[i]
		set_(ns, pu)
		run("args[0](args[1])", paso, i + 1, delayFrames=esp)
	open('C:/td_puente/p_log.txt', 'w').write('')
	paso(0)
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
