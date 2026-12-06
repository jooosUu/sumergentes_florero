import re, ast, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()

def reemplazar_bloque(nombre, nuevo):
	global s
	m = re.search(r"(# -+[^\n]*\n)?" + nombre + r" = r'''.*?'''\n", s, re.S)
	assert m, nombre
	s = s[:m.start()] + nuevo + s[m.end():]

Q = "'''"

reemplazar_bloque('COD_TRACK_DATOS', "# ---------------------------------------------------------------- datos de tracking (desde Blender) + seleccion de blobs\nCOD_TRACK_DATOS = r" + Q + r"""import json, math
_d = {}
def datos():
	if not _d:
		_d.update(json.load(open(parent().par.Carpeta.eval() + '/render/tracking.json')))
	return _d
def indice(pos):
	return pos * (datos()['frames'] - 1) + 1
def _h(i, k):
	x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
	return x - math.floor(x)
def blobs(idx, t):
	# cajas tipo blob tracking: tamanos variados, ~1/3 rellenas (negativo), numeradas por orden de aparicion
	out = []
	for p in datos()['puntos']:
		if idx < p['f'] or _h(p['id'], 1) > 0.36:
			continue
		i = p['id']
		edad = idx - p['f']
		wpx = (28 + 85 * _h(i, 2) ** 1.6) * (0.75 if p['tipo'] == 'flor' else 1.0)
		hpx = wpx * (0.5 + 0.75 * _h(i, 3))
		k = min(1.0, edad / 10.0)
		k = 1 - (1 - k) ** 3
		jx = math.sin(t * 9 + i) * 1.2 + (_h(i, 4) - 0.5) * 22
		jy = math.cos(t * 7 + i * 1.7) * 1.2 + (_h(i, 5) - 0.5) * 22
		out.append(dict(id=i, x=p['x'] + jx / 1280.0, y=p['y'] + jy / 720.0, w=wpx * k / 1280.0, h=hpx * k / 720.0,
		                lleno=_h(i, 6) < 0.33, f=p['f']))
	out.sort(key=lambda b: (b['f'], b['id']))
	for n, b in enumerate(out):
		b['n'] = n + 1
	return out
""" + Q + "\n")

reemplazar_bloque('COD_TRAZOS', "# ---------------------------------------------------------------- blob tracking: rectangulos rojos/blancos + lineas blancas\nCOD_TRAZOS = r" + Q + r"""import math
R = '__R__'
A = 16.0 / 9.0
ROJO = (1.0, 0.05, 0.07, 1.0)
BLANCO = (1.0, 1.0, 1.0, 1.0)
LINEA = (0.75, 0.75, 0.75, 1.0)
def seg(sop, x0, y0, x1, y1, w, col):
	dx, dy = x1 - x0, y1 - y0
	L = math.hypot(dx, dy)
	if L < 1e-6:
		return
	nx, ny = -dy / L * w, dx / L * w
	poly = sop.appendPoly(4, closed=True, addPoints=True)
	for j, (px, py) in enumerate(((x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny))):
		pt = poly[j].point
		pt.P = (px, py, 0)
		pt.Cd = col
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.pointAttribs.create('Cd')
	if not op(R + '/controles').par.Tracking.eval():
		return
	T = op(R + '/tracking_datos').module
	bl = T.blobs(T.indice(op(R + '/estado')['pos'].eval()), absTime.seconds)
	W = 0.0011
	# lineas que encadenan los blobs (como en la referencia)
	for i, a in enumerate(bl):
		for j in (i + 1, i + 3):
			if j >= len(bl) or (j == i + 3 and a['id'] % 2):
				continue
			b = bl[j]
			if math.hypot((a['x'] - b['x']) * A, a['y'] - b['y']) < 0.55:
				seg(scriptOp, a['x'] * A, a['y'], b['x'] * A, b['y'], W * 0.7, LINEA)
	# rectangulos: rojos (contorno) o blancos (los rellenos en negativo)
	for b in bl:
		x0, x1 = (b['x'] - b['w'] / 2) * A, (b['x'] + b['w'] / 2) * A
		y0, y1 = b['y'] - b['h'] / 2, b['y'] + b['h'] / 2
		col = BLANCO if b['lleno'] else ROJO
		w = W * (0.8 if b['lleno'] else 1.3)
		seg(scriptOp, x0, y0, x1, y0, w, col); seg(scriptOp, x1, y0, x1, y1, w, col)
		seg(scriptOp, x1, y1, x0, y1, w, col); seg(scriptOp, x0, y1, x0, y0, w, col)
	return
""" + Q + "\n\n# ---------------------------------------------------------------- mascara de los blobs rellenos (se ven en negativo)\nCOD_RELLENO = r" + Q + r"""R = '__R__'
A = 16.0 / 9.0
def onCook(scriptOp):
	scriptOp.clear()
	if not op(R + '/controles').par.Tracking.eval():
		return
	T = op(R + '/tracking_datos').module
	for b in T.blobs(T.indice(op(R + '/estado')['pos'].eval()), absTime.seconds):
		if not b['lleno']:
			continue
		x0, x1 = (b['x'] - b['w'] / 2) * A, (b['x'] + b['w'] / 2) * A
		y0, y1 = b['y'] - b['h'] / 2, b['y'] + b['h'] / 2
		poly = scriptOp.appendPoly(4, closed=True, addPoints=True)
		for j, (px, py) in enumerate(((x0, y0), (x1, y0), (x1, y1), (x0, y1))):
			poly[j].point.P = (px, py, 0)
	return
""" + Q + "\n")

reemplazar_bloque('COD_ETIQUETAS', "# ---------------------------------------------------------------- numeros de los blobs (Text TOP con tabla de especificacion)\nCOD_ETIQUETAS = r" + Q + r"""R = '__R__'
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.appendRow(['text', 'x', 'y'])
	if not op(R + '/controles').par.Tracking.eval():
		return
	T = op(R + '/tracking_datos').module
	W, H = __W__, __H__
	for b in T.blobs(T.indice(op(R + '/estado')['pos'].eval()), absTime.seconds):
		if b['w'] * W < 14:
			continue
		scriptOp.appendRow([str(b['n']), int((b['x'] + b['w'] / 2) * W - 6), int((b['y'] + b['h'] / 2) * H - 22)])
	return
""" + Q + "\n")

rep = [
	("	idx = e['pos'].eval() * 159.0 + 1\n	d = op(R + '/tracking_datos').module.datos()\n	vivos",
	 "	T = op(R + '/tracking_datos').module\n	idx = T.indice(e['pos'].eval())\n	d = T.datos()\n	vivos"),
	("'NODOS        %3d\\n'", "'BLOBS        %3d\\n'"),
	("vivos = sum(1 for p in d['puntos'] if idx >= p['f'])", "vivos = len(T.blobs(idx, 0))"),
	("FC = 119.0 / 159.0                                   # fraccion de la secuencia que es crecimiento (sin flores)\n", ""),
	("	pos = e.par.value8.eval()\n", "	pos = e.par.value8.eval()\n	D = op(R + '/tracking_datos').module.datos()\n	FC = (D['crece'] - 1.0) / (D['frames'] - 1.0)          # parte de la secuencia que es crecimiento (sin flores)\n"),
	("		obj, vel = min(1.0, nivel / lleno), 0.7", "		obj, vel = min(1.0, nivel / lleno), 1.8"),
	("		obj, vel = 1.0, 0.7", "		obj, vel = 1.0, 1.8"),
	("		pos = max(0.0, pos - dt * 0.09 * vel_c)          # se devuelve (~11 s)", "		pos = max(0.0, pos - dt * 0.12 * vel_c)          # se devuelve (~8 s)"),
	("	setmenu(arb, 'indexunit', 'fraction')", "	setmenu(arb, 'indexunit', 'fraction')\n	setp(arb, 'interp', True)"),
	("VAI = \"(math.sin(absTime.seconds * 0.7) * 0.55 + math.sin(absTime.seconds * 1.9 + 1.3) * 0.18)",
	 "VAI = \"(math.sin(absTime.seconds * 1.15) * 0.6 + math.sin(absTime.seconds * 2.9 + 1.3) * 0.2)"),
	("	setexpr(mg, 'colorg', \"0.55 + %s['brillo'] * 0.3\" % E)\n	setexpr(mg, 'colorb', \"0.15 + %s['brillo'] * 0.3\" % E)",
	 "	setexpr(mg, 'colorg', \"0.06 + %s['brillo'] * 0.35\" % E)\n	setexpr(mg, 'colorb', \"0.05 + %s['brillo'] * 0.3\" % E)"),
	("		col = (0.35, 0.85, 0.75, 1.0) if rnd.random() < 0.7 else (1.0, 0.75, 0.4, 1.0)", "		col = (0.9, 0.9, 0.9, 1.0) if rnd.random() < 0.65 else (1.0, 0.08, 0.08, 1.0)"),
	("setexpr(ms, 'colorr', \"0.5 * \" + pulso); setexpr(ms, 'colorg', \"1.0 * \" + pulso); setexpr(ms, 'colorb', \"0.8 * \" + pulso)",
	 "setexpr(ms, 'colorr', \"1.0 * \" + pulso); setexpr(ms, 'colorg', \"0.08 * \" + pulso); setexpr(ms, 'colorb', \"0.08 * \" + pulso)"),
	("		tabla.appendRow([0.0, 0.07, 0.04, 0.025, 1])\n		tabla.appendRow([0.35, 0.015, 0.02, 0.026, 1])\n		tabla.appendRow([1.0, 0.003, 0.004, 0.008, 1])",
	 "		tabla.appendRow([0.0, 0.07, 0.004, 0.006, 1])\n		tabla.appendRow([0.3, 0.012, 0.004, 0.005, 1])\n		tabla.appendRow([1.0, 0.0, 0.0, 0.0, 1])"),
	("	setp(txt, 'font', 'Consolas'); setp(txt, 'fontsizex', 10); setp(txt, 'fontsizey', 10)\n	setp(txt, 'fontcolorr', 0.55); setp(txt, 'fontcolorg', 0.95); setp(txt, 'fontcolorb', 1.0); setp(txt, 'bgalpha', 0)",
	 "	setp(txt, 'font', 'Courier New'); setp(txt, 'fontsizex', 19); setp(txt, 'fontsizey', 19)\n	setp(txt, 'fontcolorr', 1.0); setp(txt, 'fontcolorg', 1.0); setp(txt, 'fontcolorb', 1.0); setp(txt, 'bgalpha', 0)"),
	("	setp(ht, 'fontcolorr', 0.6); setp(ht, 'fontcolorg', 1.0); setp(ht, 'fontcolorb', 0.95); setp(ht, 'bgalpha', 0)",
	 "	setp(ht, 'fontcolorr', 1.0); setp(ht, 'fontcolorg', 1.0); setp(ht, 'fontcolorb', 1.0); setp(ht, 'bgalpha', 0)"),
	("setp(ht, 'font', 'Consolas'); setp(ht, 'fontsizex', 13); setp(ht, 'fontsizey', 13)", "setp(ht, 'font', 'Courier New'); setp(ht, 'fontsizex', 15); setp(ht, 'fontsizey', 15)"),
	("	et = nodo(scriptDAT, 'etiquetas', 6, 15)",
	 """	g = geo('geoRelleno', 4, 14)
	d = g.create(textDAT, 'codigo'); d.text = COD_RELLENO.replace('__R__', RP)
	s = g.create(scriptSOP, 'script'); setp(s, 'callbacks', 'codigo'); s.display = True; s.render = True
	mr_ = nodo(constantMAT, 'mat_relleno', 5, 14)
	g.par.material = mr_
	renr = nodo(renderTOP, 'render_relleno', 7, 14)
	setp(renr, 'camera', 'cam_tracking'); setp(renr, 'lights', ''); setp(renr, 'geometry', 'geoRelleno')
	setmenu(renr, 'outputresolution', 'custom'); setp(renr, 'resolutionw', ANCHO); setp(renr, 'resolutionh', ALTO)
	setmenu(renr, 'antialias', '4'); setmenu(renr, 'cullface', 'neither'); setp(renr, 'bgcolora', 0.0)

	et = nodo(scriptDAT, 'etiquetas', 6, 15)"""),
	("	c4 = nodo(addTOP, 'con_tracking', 10, 8); c4.inputConnectors[0].connect(c3); c4.inputConnectors[1].connect(vaiven('vaiven_tracking', rent, 8, 9))",
	 """	neg = nodo(levelTOP, 'negativo', 9, 10); neg.inputConnectors[0].connect(c3); setp(neg, 'invert', 1.0)
	cut = nodo(multiplyTOP, 'negativo_en_blobs', 10, 10)
	cut.inputConnectors[0].connect(neg); cut.inputConnectors[1].connect(vaiven('vaiven_relleno', renr, 8, 10))
	c3b = nodo(overTOP, 'con_negativo', 10, 9); c3b.inputConnectors[0].connect(cut); c3b.inputConnectors[1].connect(c3)
	c4 = nodo(overTOP, 'con_tracking', 10, 8); c4.inputConnectors[0].connect(vaiven('vaiven_tracking', rent, 8, 9)); c4.inputConnectors[1].connect(c3b)"""),
]
for a, b in rep:
	assert a in s, a[:90]
	s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
for m in re.finditer(r"(\w+) = r'''(.*?)'''", s, re.S):
	ast.parse(m.group(2).replace('__R__', 'x').replace('__LISTA__', 's').replace('__CANAL__', 'c').replace('__W__', '1').replace('__H__', '1'))
print('ok')
