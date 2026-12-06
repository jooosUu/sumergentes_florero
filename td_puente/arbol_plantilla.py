# SUMERGENTES - FLORERO DE AGUA con ARBOLITO 3D (Blender) + TRACKING
# Construye /project1/florero_arbol. El monitor va detras del florero real: el tronco
# sale del borde de abajo de la pantalla, como si naciera del florero.
#
#   SURGE        el nivel de agua adelanta la secuencia del arbol (render/arbol, 160 cuadros de Blender)
#   SE FRAGMENTA pasada la mitad, grietas de luz suben desde el florero
#   SE ROMPE     lleno -> el florero estalla en fragmentos de barro y el arbol florece
#   al vaciarlo  la secuencia se devuelve, el arbol se seca y renace
#   TRACKING     cuadros, IDs y esqueleto sobre cada rama y flor que aparece (render/tracking.json)
#
# Entrada: ESP32 (esp32_agua.ino) por serial: nivel 0.00-1.00 por linea.
# Prueba sin hardware: mantener A = verter agua, S = vaciar (foco en la ventana de TD).
# Uso (Textport): exec(open(r'RUTA/scripts/construir_arbol.py', encoding='utf-8').read())
# El arbol se regenera con blender/arbolito.py (ver blender/LEEME.txt).

CARPETA = globals().get('CARPETA', 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner')
PADRE = op('/project1')
NOMBRE = 'florero_arbol'
ANCHO, ALTO = 1280, 720
errores = []

def setp(o, nombre, valor):
	try:
		setattr(o.par, nombre, valor)
	except Exception as e:
		errores.append('%s.%s: %s' % (o.path, nombre, e))

def setexpr(o, nombre, expr):
	try:
		p = getattr(o.par, nombre)
		p.expr = expr
		p.mode = ParMode.EXPRESSION
	except Exception as e:
		errores.append('%s.%s: %s' % (o.path, nombre, e))

def setmenu(o, nombre, contiene):
	try:
		p = getattr(o.par, nombre)
		for n in p.menuNames:
			if contiene in n.lower():
				p.val = n
				return
		errores.append('%s.%s: "%s" no esta en %s' % (o.path, nombre, contiene, p.menuNames))
	except Exception as e:
		errores.append('%s.%s: %s' % (o.path, nombre, e))

#@@PARTES@@

# ---------------------------------------------------------------- datos de tracking (desde Blender)
COD_TRACK_DATOS = r'''import json
_d = {}
def datos():
	if not _d:
		_d.update(json.load(open(parent().par.Carpeta.eval() + '/render/tracking.json')))
	return _d
'''

# ---------------------------------------------------------------- trazos del tracking (cuadros + esqueleto)
COD_TRAZOS = r'''import math
R = '__R__'
A = 16.0 / 9.0
def seg(sop, x0, y0, x1, y1, w, col):
	dx, dy = x1 - x0, y1 - y0
	L = math.hypot(dx, dy)
	if L < 1e-6:
		return
	nx, ny = -dy / L * w, dx / L * w
	poly = sop.appendPoly(4, closed=True, addPoints=True)
	for j, (px, py) in enumerate(((x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny))):
		p = poly[j].point
		p.P = (px, py, 0)
		p.Cd = col
def caja(sop, cx, cy, s, w, col):
	c = s * 0.35
	for sx in (-1, 1):
		for sy in (-1, 1):
			x, y = cx + sx * s, cy + sy * s
			seg(sop, x, y, x - sx * c, y, w, col)
			seg(sop, x, y, x, y - sy * c, w, col)
	seg(sop, cx - s * 0.15, cy, cx + s * 0.15, cy, w * 0.7, col)
	seg(sop, cx, cy - s * 0.15, cx, cy + s * 0.15, w * 0.7, col)
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.pointAttribs.create('Cd')
	e = op(R + '/estado')
	if not op(R + '/controles').par.Tracking.eval():
		return
	idx = e['pos'].eval() * 159.0 + 1
	seco = e['seco'].eval()
	t = absTime.seconds
	d = op(R + '/tracking_datos').module.datos()
	W = 0.0016
	# esqueleto: linea de la base a la punta de cada rama, crece con ella
	for r in d['ramas']:
		if idx <= r['f0']:
			continue
		k = min(1.0, (idx - r['f0']) / max(0.5, r['f1'] - r['f0']))
		(bx, by), (px, py) = r['base'], r['punta']
		a = 0.55 if r['prof'] <= 1 else 0.35
		col = (0.3 * a, 0.95 * a * (1 - seco * 0.5), 1.0 * a * (1 - seco * 0.7), 1.0)
		seg(scriptOp, bx * A, by, (bx + (px - bx) * k) * A, by + (py - by) * k, W * (1.3 if r['prof'] <= 1 else 0.9), col)
	# cajas de tracking sobre puntas y flores
	for p in d['puntos']:
		edad = idx - p['f']
		if edad < 0:
			continue
		flor = p['tipo'] == 'flor'
		s = 0.022 if flor else (0.034, 0.03, 0.026, 0.022, 0.02)[min(4, p['prof'] - 1)]
		pop = 1.0 + 0.8 * max(0.0, 1.0 - edad / 6.0)                     # aparece grande y se ajusta
		resp = 1.0 + 0.04 * math.sin(t * 3 + p['id'])
		if flor:
			col = (1.0, 0.45 + 0.2 * (1 - seco), 0.7 * (1 - seco), 1.0)
		else:
			col = (0.55, 1.0, 0.95, 1.0) if edad < 8 else (0.35, 0.9, 1.0, 1.0)
			col = tuple(c * (1 - seco * 0.6) for c in col[:3]) + (1.0,)
		caja(scriptOp, p['x'] * A, p['y'], s * pop * resp, W, col)
	return
'''

# ---------------------------------------------------------------- etiquetas (Text TOP con tabla de especificacion)
COD_ETIQUETAS = r'''R = '__R__'
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.appendRow(['text', 'x', 'y'])
	e = op(R + '/estado')
	if not op(R + '/controles').par.Tracking.eval():
		return
	idx = e['pos'].eval() * 159.0 + 1
	d = op(R + '/tracking_datos').module.datos()
	W, H = __W__, __H__
	for p in d['puntos']:
		if idx < p['f'] + 3:
			continue
		if p['tipo'] == 'flor':
			txt = 'FLR_%03d' % (p['id'] - 1000)
		elif p['prof'] <= 2:
			txt = 'BR_%03d  %.3f %.3f' % (p['id'], p['x'], p['y'])
		else:
			continue
		scriptOp.appendRow([txt, int(p['x'] * W + 16), int(p['y'] * H + 10)])
	return
'''

COD_HUD = r'''R = '__R__'
def onCook(scriptOp):
	e = op(R + '/estado')
	L = op(R + '/logica').module
	idx = e['pos'].eval() * 159.0 + 1
	d = op(R + '/tracking_datos').module.datos()
	vivos = sum(1 for p in d['puntos'] if idx >= p['f'])
	ramas = sum(1 for r in d['ramas'] if idx > r['f0'])
	fase = {'crece': 'SURGE' if e['grieta'].eval() < 0.05 else 'SE FRAGMENTA', 'roto': 'SE ROMPE', 'muere': 'SE SECA'}[L.S['fase']]
	scriptOp.text = ('SUMERGENTES // FLORERO 01\n'
	                 'NIVEL AGUA   %5.1f %%\n'
	                 'CRECIMIENTO  %5.1f %%\n'
	                 'RAMAS        %3d\n'
	                 'NODOS        %3d\n'
	                 'ESTADO       %s') % (e['nivel'].eval() * 100, e['crec'].eval() * 100, ramas, vivos, fase)
	return
'''

# ---------------------------------------------------------------- logica: surge -> se fragmenta -> se rompe
COD_LOGICA = r'''import math
R = '__R__'
S = {'sim': 0.0, 'fase': 'crece', 't': 0.0, 'prev': 0.0, 'flash': 0.0}
FC = 119.0 / 159.0                                   # fraccion de la secuencia que es crecimiento (sin flores)

def onFrameStart(frame):
	c = op(R + '/controles')
	e = op(R + '/estado')
	if c.par.Congelar.eval():
		return
	dt = min(0.1, max(0.001, absTime.stepSeconds))
	k = op(R + '/teclado')
	if k.numChans > 1:                                   # A = verter, S = vaciar
		d = 0.07 * (k[0].eval() > 0.5) - 0.45 * (k[1].eval() > 0.5)
		S['sim'] = min(1.0, max(0.0, S['sim'] + d * dt))
	nivel = max(op(R + '/sensor')['nivel'].eval(), S['sim'])
	lleno = max(0.05, c.par.Lleno.eval())
	crec = e.par.value0.eval()
	seco = e.par.value5.eval()
	pos = e.par.value8.eval()
	vel_c = c.par.Velocidad.eval()

	if S['fase'] == 'crece':
		obj, vel = min(1.0, nivel / lleno), 0.7
		if nivel >= lleno and crec > 0.97:
			S['fase'] = 'roto'; S['t'] = 0.0; S['flash'] = 1.0
	elif S['fase'] == 'roto':
		obj, vel = 1.0, 0.7
		S['t'] += dt
		if nivel < 0.1:
			S['fase'] = 'muere'
	else:
		obj, vel = 0.0, 0.0
		seco = min(1.0, seco + dt * 0.5)
	crec += (obj - crec) * min(1.0, dt * vel * vel_c)
	if abs(obj - crec) < 0.002:
		crec = obj

	# posicion en la secuencia del arbol (0 = semilla, FC = crecido, 1 = florecido)
	if S['fase'] == 'crece':
		pos = crec * FC
	elif S['fase'] == 'roto':
		pos = min(1.0, FC + (1 - FC) * min(1.0, S['t'] / 2.5))
	else:
		pos = max(0.0, pos - dt * 0.09 * vel_c)          # se devuelve (~11 s)
		crec = pos / FC if pos < FC else 1.0
		if pos <= 0.0:
			e.par.value4 = int(e.par.value4.eval()) + 1
			seco = 0.0
			crec = 0.0
			S['fase'] = 'crece'

	if S['fase'] == 'crece':
		grieta = min(1.0, max(0.0, (crec - 0.45) / 0.5))
		rompe = -1.0
	elif S['fase'] == 'roto':
		grieta = 1.0
		rompe = S['t']
	else:
		grieta = min(1.0, pos * 1.3)
		rompe = -1.0

	d = max(0.0, crec - S['prev']) / dt
	S['prev'] = crec
	S['flash'] *= 0.93
	brillo = e.par.value2.eval()
	brillo += (min(1.0, d * 2.5 + S['flash'] * 2.0) - brillo) * min(1.0, dt * 6)

	e.par.value0 = crec
	e.par.value1 = grieta
	e.par.value2 = brillo
	e.par.value5 = seco
	e.par.value6 = rompe
	e.par.value7 = nivel
	e.par.value8 = pos
	return
'''

# =====================================================================
def construir():
	if PADRE.op(NOMBRE):
		PADRE.op(NOMBRE).destroy()
	R = PADRE.create(baseCOMP, NOMBRE)
	R.nodeX, R.nodeY = 0, 0
	RP = R.path
	pg0 = R.appendCustomPage('Proyecto')
	pg0.appendFolder('Carpeta')[0].val = CARPETA

	def nodo(tipo, n, x, y):
		o = R.create(tipo, n)
		o.nodeX, o.nodeY = x * 200, -y * 150
		return o

	def dat(n, texto, x, y):
		d = nodo(textDAT, n, x, y)
		d.text = texto.replace('__R__', RP)
		return d

	E = "op('%s/estado')" % RP

	# ---- controles
	ctrl = nodo(baseCOMP, 'controles', 0, -1)
	pg = ctrl.appendCustomPage('Florero')
	pg.appendToggle('Congelar')[0].val = False
	vp = pg.appendFloat('Velocidad')[0]; vp.val = 1.0; vp.normMax = 3
	lp = pg.appendFloat('Lleno', label='Nivel que cuenta como lleno')[0]; lp.val = 0.95; lp.normMax = 1
	pg.appendToggle('Tracking', label='Mostrar tracking')[0].val = True
	pg.appendToggle('Hud', label='Mostrar panel de datos')[0].val = True
	pp = pg.appendStr('Puerto', label='Puerto ESP32 (COM)')[0]; pp.val = 'COM3'
	pg.appendToggle('Usarserial', label='Leer ESP32')[0].val = False

	# ---- entradas
	sen = nodo(constantCHOP, 'sensor', 0, 0)
	setp(sen, 'name0', 'nivel')
	cb = dat('serial_callbacks', COD_SERIAL, 0, 2)
	ser = nodo(serialDAT, 'serial_esp32', 0, 1)
	setp(ser, 'baudrate', 115200); setmenu(ser, 'format', 'line')
	setp(ser, 'callbacks', cb.name); setp(ser, 'maxlines', 20)
	setexpr(ser, 'port', "parent().op('controles').par.Puerto.eval()")
	setexpr(ser, 'active', "parent().op('controles').par.Usarserial.eval()")
	tec = nodo(keyboardinCHOP, 'teclado', 1, 0)
	setp(tec, 'keys', 'a s')

	# ---- estado + logica
	est = nodo(constantCHOP, 'estado', 2, 0)
	for i, (n, v) in enumerate([('crec', 0), ('grieta', 0), ('brillo', 0), ('libre', 0), ('semilla', 1),
	                            ('seco', 0), ('rompe', -1), ('nivel', 0), ('pos', 0)]):
		setp(est, 'name%d' % i, n); setp(est, 'value%d' % i, v)
	log = nodo(executeDAT, 'logica', 2, 1)
	log.text = COD_LOGICA.replace('__R__', RP)
	setp(log, 'framestart', True); setp(log, 'active', True)
	dat('generador', GENERADOR, 3, 1)
	td_ = nodo(textDAT, 'tracking_datos', 3, 2); td_.text = COD_TRACK_DATOS

	# ---- ARBOL: secuencia de Blender controlada por el agua
	arb = nodo(moviefileinTOP, 'arbol', 1, 4)
	setexpr(arb, 'file', "parent().par.Carpeta.eval() + '/render/arbol'")
	setmenu(arb, 'playmode', 'specify')
	setmenu(arb, 'indexunit', 'frame')
	setexpr(arb, 'index', "%s['pos'] * 159" % E)
	tin = nodo(constantTOP, 'tinte_seco', 1, 5)
	setmenu(tin, 'outputresolution', 'custom'); setp(tin, 'resolutionw', ANCHO); setp(tin, 'resolutionh', ALTO)
	setexpr(tin, 'colorr', "1 - %s['seco'] * 0.25" % E)
	setexpr(tin, 'colorg', "1 - %s['seco'] * 0.5" % E)
	setexpr(tin, 'colorb', "1 - %s['seco'] * 0.75" % E)
	mul = nodo(multiplyTOP, 'arbol_seco', 2, 4)
	mul.inputConnectors[0].connect(arb); mul.inputConnectors[1].connect(tin)
	hsv = nodo(hsvadjustTOP, 'arbol_color', 3, 4)
	hsv.inputConnectors[0].connect(mul)
	setexpr(hsv, 'saturationmult', "1.1 - %s['seco'] * 0.6" % E)

	def geo(n, x, y):
		g = nodo(geometryCOMP, n, x, y)
		for ch in list(g.children):
			ch.destroy()
		return g

	TUBO = (('instancetx', 'tx'), ('instancety', 'ty'), ('instancetz', 'tz'), ('instancerz', 'rz'),
	        ('instancesx', 'sx'), ('instancesy', 'sy'), ('instancesz', 'sz'))

	# ---- grietas de luz
	ig = nodo(scriptCHOP, 'inst_grietas', 3, 8)
	dg = dat('inst_grietas_cod', COD_TUBOS.replace('__LISTA__', 'grietas').replace('__CANAL__', 'grieta'), 2, 8)
	setp(ig, 'callbacks', dg.name)
	mg = nodo(constantMAT, 'mat_grietas', 5, 8)
	setp(mg, 'colorr', 1.0)
	setexpr(mg, 'colorg', "0.55 + %s['brillo'] * 0.3" % E)
	setexpr(mg, 'colorb', "0.15 + %s['brillo'] * 0.3" % E)
	g = geo('geoGrietas', 4, 8)
	tb = g.create(tubeSOP, 'tubo')
	setmenu(tb, 'orient', 'y')
	setp(tb, 'rad1', 1.0); setp(tb, 'rad2', 0.97); setp(tb, 'height', 1.0); setp(tb, 'ty', 0.5)
	setp(tb, 'cols', 8); setp(tb, 'rows', 1); setp(tb, 'cap', False)
	tb.display = True; tb.render = True
	g.par.material = mg
	setp(g, 'instancing', True); setp(g, 'instanceop', ig.path)
	for a, c in TUBO:
		setp(g, a, c)

	# ---- fragmentos, particulas, semilla de luz
	mfr = nodo(constantMAT, 'mat_fragmentos', 5, 9)
	setp(mfr, 'applypointcolor', True); setmenu(mfr, 'cullface', 'neither')
	g = geo('geoFragmentos', 4, 9)
	d = g.create(textDAT, 'codigo'); d.text = COD_FRAGMENTOS.replace('__R__', RP)
	s = g.create(scriptSOP, 'script'); setp(s, 'callbacks', 'codigo'); s.display = True; s.render = True
	g.par.material = mfr
	mp_ = nodo(constantMAT, 'mat_particulas', 5, 10)
	setp(mp_, 'applypointcolor', True)
	g = geo('geoParticulas', 4, 10)
	d = g.create(textDAT, 'codigo'); d.text = COD_PART.replace('__R__', RP)
	s = g.create(scriptSOP, 'script'); setp(s, 'callbacks', 'codigo'); s.display = True; s.render = True
	g.par.material = mp_
	ms = nodo(constantMAT, 'mat_semilla', 5, 11)
	pulso = "(0.6 + 0.4 * math.sin(absTime.seconds * 2.2)) * max(0, 1 - %s['pos'] * 25)" % E
	setexpr(ms, 'colorr', "0.5 * " + pulso); setexpr(ms, 'colorg', "1.0 * " + pulso); setexpr(ms, 'colorb', "0.8 * " + pulso)
	g = geo('geoSemilla', 4, 11)
	sp = g.create(sphereSOP, 'esfera')
	setp(sp, 'radx', 0.04); setp(sp, 'rady', 0.04); setp(sp, 'radz', 0.04); setp(sp, 'ty', -0.25); setp(sp, 'tz', 0.2)
	sp.display = True; sp.render = True
	g.par.material = ms

	cam = nodo(cameraCOMP, 'cam', 6, 8)
	setp(cam, 'tx', 0.0); setp(cam, 'ty', 1.25); setp(cam, 'tz', 3.9)
	ren = nodo(renderTOP, 'render_efectos', 7, 8)
	setp(ren, 'camera', 'cam'); setp(ren, 'lights', ''); setp(ren, 'geometry', 'geoGrietas geoFragmentos geoParticulas geoSemilla')
	setmenu(ren, 'outputresolution', 'custom'); setp(ren, 'resolutionw', ANCHO); setp(ren, 'resolutionh', ALTO)
	setmenu(ren, 'antialias', '8'); setmenu(ren, 'cullface', 'neither'); setp(ren, 'bgcolora', 0.0)

	# ---- TRACKING: trazos (ortografico, coordenadas de pantalla) + etiquetas + panel
	mt = nodo(constantMAT, 'mat_tracking', 5, 13)
	setp(mt, 'applypointcolor', True); setmenu(mt, 'cullface', 'neither')
	g = geo('geoTracking', 4, 13)
	d = g.create(textDAT, 'codigo'); d.text = COD_TRAZOS.replace('__R__', RP)
	s = g.create(scriptSOP, 'script'); setp(s, 'callbacks', 'codigo'); s.display = True; s.render = True
	g.par.material = mt
	camt = nodo(cameraCOMP, 'cam_tracking', 6, 13)
	setmenu(camt, 'projection', 'ortho'); setp(camt, 'orthowidth', 16.0 / 9.0)
	setp(camt, 'tx', 8.0 / 9.0); setp(camt, 'ty', 0.5); setp(camt, 'tz', 5)
	rent = nodo(renderTOP, 'render_tracking', 7, 13)
	setp(rent, 'camera', 'cam_tracking'); setp(rent, 'lights', ''); setp(rent, 'geometry', 'geoTracking')
	setmenu(rent, 'outputresolution', 'custom'); setp(rent, 'resolutionw', ANCHO); setp(rent, 'resolutionh', ALTO)
	setmenu(rent, 'antialias', '8'); setmenu(rent, 'cullface', 'neither'); setp(rent, 'bgcolora', 0.0)

	et = nodo(scriptDAT, 'etiquetas', 6, 15)
	de = dat('etiquetas_cod', COD_ETIQUETAS.replace('__W__', str(ANCHO)).replace('__H__', str(ALTO)), 5, 15)
	setp(et, 'callbacks', de.name)
	txt = nodo(textTOP, 'texto_tracking', 7, 15)
	setmenu(txt, 'outputresolution', 'custom'); setp(txt, 'resolutionw', ANCHO); setp(txt, 'resolutionh', ALTO)
	setp(txt, 'specdat', et.path); setp(txt, 'text', '')
	setp(txt, 'font', 'Consolas'); setp(txt, 'fontsizex', 10); setp(txt, 'fontsizey', 10)
	setp(txt, 'fontcolorr', 0.55); setp(txt, 'fontcolorg', 0.95); setp(txt, 'fontcolorb', 1.0); setp(txt, 'bgalpha', 0)
	setmenu(txt, 'alignx', 'left'); setmenu(txt, 'aligny', 'bottom')

	hud = nodo(scriptDAT, 'hud_texto', 6, 16)
	dh = dat('hud_cod', COD_HUD, 5, 16)
	setp(hud, 'callbacks', dh.name)
	ht = nodo(textTOP, 'hud', 7, 16)
	setmenu(ht, 'outputresolution', 'custom'); setp(ht, 'resolutionw', ANCHO); setp(ht, 'resolutionh', ALTO)
	setp(ht, 'dat', hud.path); setp(ht, 'font', 'Consolas'); setp(ht, 'fontsizex', 13); setp(ht, 'fontsizey', 13)
	setp(ht, 'fontcolorr', 0.6); setp(ht, 'fontcolorg', 1.0); setp(ht, 'fontcolorb', 0.95); setp(ht, 'bgalpha', 0)
	setmenu(ht, 'alignx', 'left'); setmenu(ht, 'aligny', 'top')
	setp(ht, 'positionx', 36); setp(ht, 'positiony', -30)
	setexpr(ht, 'fontalpha', "parent().op('controles').par.Hud.eval() * 0.85")

	# ---- composicion final
	fondo = nodo(rampTOP, 'fondo', 1, 7)
	setmenu(fondo, 'outputresolution', 'custom'); setp(fondo, 'resolutionw', ANCHO); setp(fondo, 'resolutionh', ALTO)
	setmenu(fondo, 'type', 'vert')
	try:
		tabla = fondo.par.dat.eval()
		if isinstance(tabla, str):
			tabla = R.op(tabla)
		tabla.clear()
		tabla.appendRow(['pos', 'r', 'g', 'b', 'a'])
		tabla.appendRow([0.0, 0.07, 0.04, 0.025, 1])
		tabla.appendRow([0.35, 0.015, 0.02, 0.026, 1])
		tabla.appendRow([1.0, 0.003, 0.004, 0.008, 1])
	except Exception as ex:
		errores.append('fondo: %s' % ex)

	c1 = nodo(overTOP, 'arbol_sobre_fondo', 4, 5)
	c1.inputConnectors[0].connect(hsv); c1.inputConnectors[1].connect(fondo)
	c2 = nodo(overTOP, 'con_efectos', 8, 6)
	c2.inputConnectors[0].connect(ren); c2.inputConnectors[1].connect(c1)
	umb = nodo(levelTOP, 'umbral', 8, 4)
	umb.inputConnectors[0].connect(c2)
	setp(umb, 'blacklevel', 0.5)
	setexpr(umb, 'brightness1', "0.35 + %s['brillo'] * 1.2" % E)
	bl = nodo(blurTOP, 'bloom', 9, 4); bl.inputConnectors[0].connect(umb); setp(bl, 'size', 30)
	c3 = nodo(addTOP, 'con_bloom', 9, 6); c3.inputConnectors[0].connect(c2); c3.inputConnectors[1].connect(bl)
	c4 = nodo(addTOP, 'con_tracking', 10, 8); c4.inputConnectors[0].connect(c3); c4.inputConnectors[1].connect(rent)
	c5 = nodo(overTOP, 'con_texto', 10, 10); c5.inputConnectors[0].connect(txt); c5.inputConnectors[1].connect(c4)
	c6 = nodo(overTOP, 'con_hud', 10, 12); c6.inputConnectors[0].connect(ht); c6.inputConnectors[1].connect(c5)

	sal = nodo(nullTOP, 'salida', 11, 6)
	sal.inputConnectors[0].connect(c6)
	sal.viewer = True
	sal.nodeX, sal.nodeY = 12 * 200, -2 * 150
	sal.nodeWidth, sal.nodeHeight = 640, 360
	ven = nodo(windowCOMP, 'ventana', 12, 8)
	setp(ven, 'winop', 'salida'); setp(ven, 'borders', False)

	for n in [c.name for c in R.children if c.name.endswith('_callbacks') and c.name != 'serial_callbacks']:
		R.op(n).destroy()

	try:
		for p in ui.panes:
			if p.type == PaneType.NETWORKEDITOR:
				p.owner = R
				p.home()
				break
	except Exception:
		pass

construir()
with open('C:/td_puente/log_arbol.txt', 'w') as f:
	f.write('OK' + chr(10) + chr(10).join(errores))
print('FLORERO ARBOL listo.', len(errores), 'avisos')
