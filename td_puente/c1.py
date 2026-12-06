for o in list(op('/project1').children):
	if o.name != 'puente_claude':
		o.destroy()
exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_agua.py', encoding='utf-8').read())
open('C:/td_puente/q_out.txt','w').write(open('C:/td_puente/log_agua.txt').read() + '\n' + str([c.name for c in op('/project1/florero_agua').children][:50]))
