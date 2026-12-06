exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_agua.py', encoding='utf-8').read())
project.realTime = False
exec(open('C:/td_puente/grabar.py').read().replace("open('C:/td_puente/q_out.txt', 'w')", "project.realTime = True; open('C:/td_puente/q_out.txt', 'w')"))
