import ast
BASE = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/'
p = BASE + 'scripts/construir_pantalla.py'
s = open(p, encoding='utf-8').read()

rep = [
	# elegir variante de explosion al azar al empezar a romperse (sin repetir la anterior)
	("def onFrameStart(frame):\n",
	 "def elegir_explosion():\n	import random\n	opciones = [v for v in (0, 1, 2) if v != S.get('var', -1)]\n	S['var'] = random.choice(opciones)          # 0 estalla | 1 se desmorona | 2 remolino\n\ndef onFrameStart(frame):\n"),
	("				S['boom'] = 0.0; S['rep'] = 0.0\n", "				S['boom'] = 0.0; S['rep'] = 0.0; elegir_explosion()\n"),
	("		S['boom'] = 0.0\n	if S['boom'] >= 0:\n		S['boom'] += dt\n", "		S['boom'] = 0.0; elegir_explosion()\n	if S['boom'] >= 0:\n		S['boom'] += dt\n"),
	("e.par.value7 = max(0.6, S['pos'])\n", "e.par.value7 = max(0.6, S['pos']); e.par.value8 = float(S.get('var', 0))\n"),
	("['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania', 'pos']", "['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania', 'pos', 'variante']"),
	("	mul = nodo(multiplyTOP, 'florero_tinte', 6, 2); mul.inputConnectors[0].connect(vid); mul.inputConnectors[1].connect(tin)\n",
	 "	vid2 = nodo(moviefileinTOP, 'florero3d_caida', 5, 2.5)\n"
	 "	setp(vid2, 'file', CARPETA + '/render/florero_caida.mov')\n"
	 "	setmenu(vid2, 'playmode', 'specify'); setmenu(vid2, 'indexunit', 'indic'); setp(vid2, 'interp', True)\n"
	 "	setexpr(vid2, 'index', \"%s['pos']\" % E)\n"
	 "	vid3 = nodo(moviefileinTOP, 'florero3d_espiral', 5, 2.7)\n"
	 "	setp(vid3, 'file', CARPETA + '/render/florero_espiral.mov')\n"
	 "	setmenu(vid3, 'playmode', 'specify'); setmenu(vid3, 'indexunit', 'indic'); setp(vid3, 'interp', True)\n"
	 "	setexpr(vid3, 'index', \"%s['pos']\" % E)\n"
	 "	var = nodo(switchTOP, 'variante_explosion', 5.5, 2)\n"
	 "	var.inputConnectors[0].connect(vid); var.inputConnectors[0].connect(vid)\n"
	 "	var.inputConnectors[1].connect(vid2); var.inputConnectors[2].connect(vid3)\n"
	 "	setexpr(var, 'index', \"int(%s['variante'])\" % E)\n"
	 "	mul = nodo(multiplyTOP, 'florero_tinte', 6, 2); mul.inputConnectors[0].connect(var); mul.inputConnectors[1].connect(tin)\n"),
]
for a, b in rep:
	assert a in s, a[:70]
	s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
print('ok')
