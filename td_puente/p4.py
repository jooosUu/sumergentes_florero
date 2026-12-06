import traceback
try:
	exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_pantalla.py', encoding='utf-8').read())
	R = op('/project1/florero_pantalla'); L = R.op('logica').module; e = R.op('estado')
	R.op('controles').par.Fuente = 'simulado'
	log = []
	def ciclo(i):
		# i-esimo ciclo: quitar el florero, capturar, devolverlo
		L.S.update({'nsim': 0, 'sim_puesto': True, 'puesto': True, 'boom': -1.0, 'rep': 0.0, 'ten': 0.0, 'pos': 1.0, 'pre_t': 0.0})
		base = 130 * i + 5
		run("args[0]()", lambda: L.S.update({'sim_puesto': False}), delayFrames=base)
		run("args[0]()", lambda: (R.op('salida').save('C:/td_puente/var%d.png' % i), log.append('ciclo %d variante=%s boom=%.1f pos=%.0f' % (i, e['variante'], e['boom'], e['pos']))), delayFrames=base + 130 + 15)
	T = [0]
	def lanzar(i):
		L.S.update({'nsim': 0, 'sim_puesto': True, 'puesto': True, 'boom': -1.0, 'rep': 0.0, 'ten': 0.0, 'pos': 1.0, 'pre_t': 0.0})
		run("args[0]()", lambda: L.S.update({'sim_puesto': False}), delayFrames=90)
		def cap():
			R.op('salida').save('C:/td_puente/var%d.png' % i)
			log.append('ciclo %d variante=%s boom=%.1f pos=%.0f' % (i, e['variante'], e['boom'], e['pos']))
			L.S['sim_puesto'] = True
			if i < 3:
				run("args[0](%d)" % (i + 1), lanzar, delayFrames=360)
			else:
				run("args[0]()", fin, delayFrames=120)
		run("args[0]()", cap, delayFrames=90 + 190)
	def fin():
		v = [R.op(n) for n in ('florero3d', 'florero3d_caida', 'florero3d_espiral')]
		open('C:/td_puente/q_out.txt', 'w').write('\n'.join(log) + '\nvideos=%s\nlog=%s errs=%s' % ([(x.width, x.errors()) for x in v], open('C:/td_puente/log_pantalla.txt').read(), R.op('logica').errors()))
	lanzar(1)
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
