# solo GLSL real, kinect como null
s = open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_kinect.py', encoding='utf-8').read()
s = s.replace("kin = nodo(kinectTOP, 'kinect', 0, 0)", "kin = nodo(nullTOP, 'kinect', 0, 0)").replace("setmenu(kin, 'image', 'depth')", "").replace("setexpr(kin, 'active', \"parent().op('controles').par.Fuente.eval() == 'kinect'\")", "")
exec(s)
open('C:/td_puente/q_out.txt', 'w').write('glsl OK ' + open('C:/td_puente/log_kinect.txt').read())
