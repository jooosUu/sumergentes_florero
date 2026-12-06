# Puente Claude <-> TouchDesigner: ejecuta C:/td_puente/cmd.py y escribe la respuesta en q_out.txt
b = op('/project1').op('puente_claude') or op('/project1').create(executeDAT, 'puente_claude')
b.nodeX, b.nodeY = -600, -800
b.text = '''import os
F = 'C:/td_puente/cmd.py'
def onFrameStart(frame):
	if frame % 15 == 0 and os.path.exists(F):
		src = open(F, encoding='utf-8').read()
		os.remove(F)
		try:
			exec(src, globals())
		except Exception:
			import traceback
			open('C:/td_puente/q_out.txt', 'w').write('ERROR ' + traceback.format_exc())
	return
'''
b.par.framestart = True
b.par.active = True
open('C:/td_puente/q_out.txt', 'w').write('puente ok')
