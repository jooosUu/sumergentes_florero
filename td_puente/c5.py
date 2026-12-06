for n in ():
	if op('/project1/' + n): op('/project1/' + n).allowCooking = False
exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_arbol.py', encoding='utf-8').read())
R = op('/project1/florero_arbol')
R.op('controles').par.Congelar = True
e = R.op('estado')
EST = [('t_a', 0.0, 0.0, 0, 0, -1), ('t_b', 0.3, 0.3 * 119 / 159, 0, 0, -1), ('t_c', 0.65, 0.65 * 119 / 159, 0.2, 0, -1),
       ('t_d', 0.95, 0.95 * 119 / 159, 0.9, 0, -1), ('t_e', 1.0, 0.9, 1.0, 0, 0.6), ('t_f', 1.0, 1.0, 1.0, 0, 3.5), ('t_g', 0.6, 0.45, 0.6, 1.0, -1)]
def paso(i):
	if i > 0:
		R.op('salida').save('C:/td_puente/%s.png' % EST[i - 1][0])
	if i >= len(EST):
		open('C:/td_puente/q_out.txt', 'w').write(open('C:/td_puente/log_arbol.txt').read())
		return
	n, crec, pos, grieta, seco, rompe = EST[i]
	e.par.value0 = crec; e.par.value8 = pos; e.par.value1 = grieta; e.par.value5 = seco; e.par.value6 = rompe; e.par.value7 = crec
	run("args[0](args[1])", paso, i + 1, delayFrames=25)
paso(0)
