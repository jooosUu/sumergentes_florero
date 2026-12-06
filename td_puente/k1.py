for o in []:
	if o.name == 'florero_arbol': o.allowCooking = False
exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_kinect.py', encoding='utf-8').read())
R = op('/project1/florero_kinect')
L = R.op('logica').module
FAKE = {'p': True, 'pub': 0.0, 'mov': 0.0}
L.sensores_sim = lambda c: (FAKE['p'], FAKE['pub'], FAKE['mov'])
# pasos: (nombre, presente, pub, mov, frames_de_espera)
PASOS = [('k_a', False, 0, 0, 40), ('k_b', True, 0.0, 0, 120), ('k_c', True, 0.1, 0.0, 150), ('k_d', True, 0.25, 0.6, 160),
         ('k_e', True, 0.3, 1.0, 330), ('k_f', True, 0.3, 1.0, 420), ('k_g', True, 0.0, 0.0, 420)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
		e = R.op('estado'); open('C:/td_puente/k_log.txt', 'a').write('%s ten=%.2f boom=%.2f etapa=%d rep=%.2f fade=%.2f\n' % (PASOS[i-1][0], e['tension'], e['boom'], e['etapa'], e['rep'], e['fade']))
	if i >= len(PASOS):
		open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_kinect.txt').read()); return
	n, p, pub, mov, esp = PASOS[i]
	FAKE.update(p=p, pub=pub, mov=mov)
	run("args[0](args[1])", paso, i + 1, delayFrames=esp)
open('C:/td_puente/k_log.txt', 'w').write('')
paso(0)
