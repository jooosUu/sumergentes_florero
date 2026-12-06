import re
s = open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_kinect.py', encoding='utf-8').read()
# version sin el glsl y sin kinect: aisla la causa
s = s.replace("kin = nodo(kinectTOP, 'kinect', 0, 0)", "kin = nodo(nullTOP, 'kinect', 0, 0)").replace("setmenu(kin, 'image', 'depth')", "").replace("setexpr(kin, 'active', \"parent().op('controles').par.Fuente.eval() == 'kinect'\")", "")
s = s.replace("gl = nodo(glslTOP, 'proyector', 4, 4)", "gl = nodo(nullTOP, 'proyector', 4, 4)")
s = re.sub(r"\tsetp\(gl, 'pixeldat'.*?setp\(gl, 'vec1valuez', float\(ANCHO\) / ALTO\)\n", "", s, flags=re.S)
exec(s)
open('C:/td_puente/q_out.txt', 'w').write('sin glsl/kinect OK ' + open('C:/td_puente/log_kinect.txt').read())
