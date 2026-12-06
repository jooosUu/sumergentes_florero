R = op('/project1/florero_arbol')
R.op('controles').par.Congelar = False
e = R.op('estado')
for i, v in enumerate([0, 0, 0, 0, 1, 0, -1, 0, 0]):
	setattr(e.par, 'value%d' % i, v)
L = R.op('logica').module
L.S.update({'sim': 0.0, 'fase': 'crece', 't': 0.0, 'prev': 0.0, 'flash': 0.0})
sen = R.op('sensor')
PASO = 4                     # frames entre capturas
TOTAL = 30 * 60
def nivel_en(f):
	s = f / 60.0
	if s < 2.5: return 0.0
	if s < 12: return min(1.0, (s - 2.5) / 9.0)
	if s < 18: return 1.0
	return 0.0
def cuadro(f, n):
	sen.par.value0 = nivel_en(f)
	R.op('salida').save('C:/td_puente/cuadros/c%04d.png' % n)
	if f + PASO < TOTAL:
		run("args[0](args[1], args[2])", cuadro, f + PASO, n + 1, delayFrames=PASO)
	else:
		sen.par.value0 = 0
		open('C:/td_puente/q_out.txt', 'w').write('grabado %d cuadros, fase final %s semilla %d' % (n + 1, L.S['fase'], e['semilla']))
cuadro(0, 0)
