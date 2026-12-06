exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_kinect.py', encoding='utf-8').read())
R = op('/project1/florero_kinect')
for n in list(op('/project1').children):
	if n.name == 'florero_arbol': n.destroy()
project.save('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/florero_kinect.toe')
open('C:/td_puente/q_out.txt', 'w').write('guardado ' + project.name + ' ' + str([c.name for c in op('/project1').children]))
