R = op('/project1/florero_agua')
R.op('controles').par.Congelar = False
R.op('estado').par.value0 = 0; R.op('estado').par.value6 = -1
L = R.op('logica').module
L.S.update({'sim': 0.0, 'fase': 'crece', 't': 0.0})
sen = R.op('sensor')
log = []
def nota(tag):
	e = R.op('estado')
	log.append('%s fase=%s crec=%.2f grieta=%.2f flor=%.2f rompe=%.2f seco=%.2f semilla=%d' % (tag, L.S['fase'], e['crec'], e['grieta'], e['flor'], e['rompe'], e['seco'], e['semilla']))
PASOS = [(0, lambda: setattr(sen.par, 'value0', 0.5)), (300, lambda: nota('t5 nivel0.5')),
         (0, lambda: setattr(sen.par, 'value0', 1.0)), (420, lambda: nota('t12 nivel1')),
         (30, lambda: R.op('salida').save('C:/td_puente/f_rompe1.png')), (30, lambda: R.op('salida').save('C:/td_puente/f_rompe2.png')),
         (60, lambda: nota('t14')),
         (0, lambda: setattr(sen.par, 'value0', 0.0)), (240, lambda: (nota('t18 vaciado'), R.op('salida').save('C:/td_puente/f_seco.png'))),
         (900, lambda: nota('t33 renace'))]
def correr(i):
	if i >= len(PASOS):
		open('C:/td_puente/q_out.txt', 'w').write('\n'.join(log))
		return
	PASOS[i][1]()
	nxt = PASOS[i + 1][0] if i + 1 < len(PASOS) else 1
	run("args[0](args[1])", correr, i + 1, delayFrames=max(1, nxt))
correr(0)
