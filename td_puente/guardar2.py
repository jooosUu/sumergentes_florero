R = op('/project1/florero_agua')
e = R.op('estado')
for i, v in enumerate([0, 0, 0, 0, 1, 0, -1, 0]):
	setattr(e.par, 'value%d' % i, v)
R.op('sensor').par.value0 = 0
R.op('logica').module.S.update({'sim': 0.0, 'fase': 'crece', 't': 0.0, 'prev': 0.0, 'flash': 0.0})
R.op('controles').par.Congelar = False
project.realTime = True
b = op('/project1/puente_claude')
b.par.active = False
b.destroy()
project.save('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/florero_agua.toe')
open('C:/td_puente/q_out.txt', 'w').write('guardado ' + str([c.name for c in op('/project1').children]))
