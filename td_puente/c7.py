exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_arbol.py', encoding='utf-8').read())
R = op('/project1/florero_arbol')
R.op('controles').par.Congelar = True
R.op('controles').par.Usarserial = False
e = R.op('estado')
FC = 269.0 / 359.0
EST = [('n_a', 0.3, 0.3 * FC, 0, 0, -1), ('n_b', 0.65, 0.65 * FC, 0.2, 0, -1), ('n_c', 0.95, 0.95 * FC, 0.9, 0, -1),
       ('n_d', 1.0, 0.86, 1.0, 0, 0.6), ('n_e', 1.0, 1.0, 1.0, 0, 3.5), ('n_f', 0.6, 0.45, 0.6, 1.0, -1)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % EST[i - 1][0])
	if i >= len(EST):
		open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_arbol.txt').read())
		return
	n, crec, pos, grieta, seco, rompe = EST[i]
	e.par.value0 = crec; e.par.value8 = pos; e.par.value1 = grieta; e.par.value5 = seco; e.par.value6 = rompe; e.par.value7 = crec
	run("args[0](args[1])", paso, i + 1, delayFrames=30)
paso(0)
