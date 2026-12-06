exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_manos.py', encoding='utf-8').read())
R = op('/project1/florero_manos')
L = R.op('logica').module
c = R.op('controles')
# (nombre, personas, agitado, acercado, frames)
PASOS = [('h_a', 0, 0, 0, 40), ('h_b', 1, 0, 0, 150), ('h_c', 3, 0, 0, 200), ('h_d', 4, 1, 0, 200), ('h_e', 6, 1, 1, 420), ('h_f', 6, 1, 1, 300), ('h_g', 1, 0, 0, 500)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
		e = R.op('estado'); open('C:/td_puente/h_log.txt', 'a').write('%s pers=%d ten=%.2f boom=%.2f etapa=%d rep=%.2f en=%.2f\n' % (PASOS[i-1][0], e['personas'], e['tension'], e['boom'], e['etapa'], e['rep'], e['energia']))
	if i >= len(PASOS):
		open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_manos.txt').read()); return
	n, p, ag, ac, esp = PASOS[i][0], PASOS[i][1], PASOS[i][2], PASOS[i][3], PASOS[i][4]
	L.S['nsim'] = p
	L.manos_sim_orig = getattr(L, 'manos_sim_orig', L.manos_sim)
	L.manos_sim = lambda t, ns, a, b, _o=L.manos_sim_orig, ag=ag, ac=ac: _o(t, ns, 1.0 if ag else 0.15, 1.0 if ac else 0.0)
	run("args[0](args[1])", paso, i + 1, delayFrames=esp)
open('C:/td_puente/h_log.txt', 'w').write('')
paso(0)
