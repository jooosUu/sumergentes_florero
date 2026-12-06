R = op('/project1/florero_agua')
R.op('controles').par.Congelar = True
e = R.op('estado')
ESTADOS = [('a_vacio', 0.08, 0, 0, 0, -1), ('b_mitad', 0.5, 0.1, 0, 0, -1), ('c_casi', 0.85, 0.8, 0, 0, -1),
           ('d_rompe', 1.0, 1.0, 0.6, 0.6, 0.5), ('e_roto', 1.0, 1.0, 0.2, 1.0, 4.0)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % ESTADOS[i - 1][0])
	if i >= len(ESTADOS):
		open('C:/td_puente/q_out.txt', 'w').write('capturas ok')
		return
	n, crec, grieta, brillo, flor, rompe = ESTADOS[i]
	e.par.value0 = crec; e.par.value1 = grieta; e.par.value2 = brillo; e.par.value3 = flor; e.par.value6 = rompe
	run("args[0](args[1])", paso, i + 1, delayFrames=20)
paso(0)
