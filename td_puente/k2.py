exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_kinect.py', encoding='utf-8').read())
R = op('/project1/florero_kinect')
L = R.op('logica').module
FAKE = {'p': True, 'pub': 0.3, 'mov': 1.0}
L.sensores_sim = lambda c: (FAKE['p'], FAKE['pub'], FAKE['mov'])
L.S['pre_t'] = 5; L.S['ten'] = 0.8
R.op('controles').par.Subida = 0.05
PASOS = [('m_a', 0.5, 'ten', 0.55), ('m_b', 0.5, 'ten', 0.8), ('m_c', 0.5, 'ten', 0.97), ('m_d', 0.4, 'boom', 0.4), ('m_e', 0.4, 'boom', 1.3), ('m_f', 0.4, 'boom', 2.4)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % PASOS[i - 1][0])
	if i >= len(PASOS):
		open('C:/td_puente/q_out.txt', 'w').write('ok'); return
	n, esp, k, v = PASOS[i]
	L.S[k] = v
	if k == 'ten':
		FAKE.update(pub=0.0, mov=0.0)
		R.op('controles').par.Bajada = 0.0
	else:
		FAKE.update(pub=0.3, mov=1.0); L.S['ten'] = 1.0
		R.op('controles').par.Bajada = 0.0
	run("args[0](args[1])", paso, i + 1, delayFrames=8)
paso(0)
