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

GENERADOR = r'''import random, math
_cache = {}

def _colgar(a, k):
	d = (-math.pi / 2 - a + math.pi) % (2 * math.pi) - math.pi
	return a + d * k

def _rama(rnd, out, p, ang, largo, pasos, w, prof, t, curv, grav, cfg, lista='segs'):
	x, y, z = p
	paso = largo / pasos
	for i in range(pasos):
		ang += curv + rnd.uniform(-cfg['jit'], cfg['jit'])
		ang -= grav * math.cos(ang)
		nx, ny = x + math.cos(ang) * paso, y + math.sin(ang) * paso
		nz = z + rnd.uniform(-0.03, 0.03)
		w1 = w * (1.0 - 0.4 * (i + 1) / pasos)
		dur = cfg['vel'] * paso * (1 + 0.25 * prof)
		out[lista].append((x, y, z, nx, ny, nz, t, t + dur, w, w1))
		u = (i + 1) / pasos
		if lista == 'segs' and prof >= cfg['hoja_prof'] and rnd.random() < cfg['hoja_prob']:
			ha = _colgar(ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.2), cfg['colgar'])
			out['hojas'].append((nx, ny, nz, ha, cfg['hoja_tam'] * rnd.uniform(0.75, 1.15), t + dur, rnd.random()))
		if prof < cfg['prof_max'] and i < pasos - 1 and rnd.random() < cfg['ramif'] * (1.0 if i > 0 else 0.3):
			lado = rnd.choice((-1, 1))
			tf, tip = _rama(rnd, out, (nx, ny, nz), ang + lado * rnd.uniform(0.45, 1.0), largo * (1 - u) * rnd.uniform(0.6, 0.95) + largo * 0.25,
			      max(2, int(pasos * 0.7)), w1 * 0.7, prof + 1, t + dur, rnd.uniform(-1, 1) * cfg['curv_hija'], grav * cfg['grav_mult'], cfg, lista)
			if lista == 'segs' and rnd.random() < cfg['flor_hija']:
				out['puntas'].append((tip, tf))
		x, y, z, w, t = nx, ny, nz, w1, t + dur
	return t, (x, y, z, ang)

CFG = dict(jit=0.1, vel=1.0, hoja_prof=1, hoja_prob=0.5, hoja_tam=0.2, colgar=0.25,
           prof_max=3, ramif=0.38, curv_hija=0.1, grav_mult=1.5, flor_hija=0.45)

PALETA = [(1.0, 0.35, 0.3), (1.0, 0.8, 0.35), (0.95, 0.95, 1.0), (1.0, 0.55, 0.75), (1.0, 0.6, 0.3), (0.7, 0.55, 1.0)]

def _planta(rnd, out):
	n = 7
	for i in range(n):
		s = (i - (n - 1) / 2) / ((n - 1) / 2)
		ang = math.pi / 2 - s * 0.6 + rnd.uniform(-0.1, 0.1)
		largo = rnd.uniform(1.7, 2.3) * (1.0 - 0.3 * abs(s))
		tf, tip = _rama(rnd, out, (s * 0.1, -0.05, rnd.uniform(-0.1, 0.1)), ang, largo, 9, 0.05 * (1 - 0.35 * abs(s)),
		                1 if abs(s) > 0.3 else 0, rnd.uniform(0, 0.12), -s * 0.025, 0.006, CFG)
		out['puntas'].append((tip, tf))
	for (x, y, z, a), tf in out['puntas']:
		out['flores'].append((x, y, z + 0.03, rnd.uniform(0.11, 0.18), tf, PALETA[rnd.randrange(len(PALETA))], rnd.choice((5, 6, 8)), rnd.random()))

def _grietas(rnd, out):
	cfg = dict(CFG, jit=0.35, ramif=0.4, prof_max=2, curv_hija=0.2, grav_mult=1.0, vel=1.0)
	for k in range(8):
		x0 = rnd.uniform(-0.35, 0.35)
		ang = math.pi / 2 - x0 * 3.0 + rnd.uniform(-0.3, 0.3)
		_rama(rnd, out, (x0, -0.32, 0.3), ang, rnd.uniform(0.5, 0.95), 8, 0.016, 1, rnd.uniform(0, 0.3), 0.0, 0.0, cfg, 'grietas')

def _normalizar(lista, i0, i1):
	tmax = max([s[i1] for s in lista] + [1e-6]) * 1.05
	return [s[:i0] + (s[i0] / tmax, s[i1] / tmax) + s[i1 + 1:] for s in lista], tmax

def generar(semilla):
	if semilla in _cache:
		return _cache[semilla]
	rnd = random.Random(semilla * 7919)
	out = {'segs': [], 'hojas': [], 'flores': [], 'puntas': [], 'grietas': []}
	_planta(rnd, out)
	tmax = max([s[7] for s in out['segs']] + [f[4] for f in out['flores']] + [1e-6]) * 1.04
	out['segs'] = [s[:6] + (s[6] / tmax, s[7] / tmax) + s[8:] for s in out['segs']]
	out['hojas'] = [h[:5] + (h[5] / tmax,) + h[6:] for h in out['hojas']]
	out['flores'] = [f[:4] + (f[4] / tmax,) + f[5:] for f in out['flores']]
	_grietas(rnd, out)
	out['grietas'], _ = _normalizar(out['grietas'], 6, 7)
	_cache[semilla] = out
	return out
'''

# ---------------------------------------------------------------- instancias de tubos (ramas y grietas)
COD_TUBOS = r'''import math
R = '__R__'
LISTA = '__LISTA__'
CANAL = '__CANAL__'
CH = ('tx', 'ty', 'tz', 'rz', 'sx', 'sy', 'sz')
def onCook(scriptOp):
	scriptOp.clear()
	e = op(R + '/estado')
	crec = e[CANAL].eval()
	g = op(R + '/generador').module.generar(int(e['semilla'].eval()))
	v = {c: [] for c in CH}
	for (x0, y0, z0, x1, y1, z1, t0, t1, w0, w1) in g[LISTA]:
		if crec <= t0:
			continue
		k = min(1.0, (crec - t0) / max(t1 - t0, 1e-5))
		dx, dy, dz = (x1 - x0) * k, (y1 - y0) * k, (z1 - z0) * k
		L = math.sqrt(dx * dx + dy * dy + dz * dz)
		v['tx'].append(x0); v['ty'].append(y0); v['tz'].append(z0)
		v['rz'].append(math.degrees(math.atan2(dy, dx)) - 90.0)
		r = w0 * 0.5
		v['sx'].append(r); v['sy'].append(L * 1.03); v['sz'].append(r)
	if not v['tx']:
		for c in CH:
			v[c].append(0.0 if c != 'ty' else -50.0)
	scriptOp.numSamples = len(v['tx'])
	for c in CH:
		scriptOp.appendChan(c).vals = v[c]
	return
'''

# ---------------------------------------------------------------- fragmentos del florero (al romperse)
COD_FRAGMENTOS = r'''import math, random
R = '__R__'
N = 70
DUR = 3.2
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.pointAttribs.create('Cd')
	e = op(R + '/estado')
	t = e['rompe'].eval()
	if t < 0 or t > DUR:
		return
	semilla = int(e['semilla'].eval())
	for i in range(N):
		rnd = random.Random(semilla * 1000 + i)
		x0 = rnd.uniform(-0.45, 0.45)
		y0 = rnd.uniform(-0.25, 0.05)
		vx = x0 * rnd.uniform(1.5, 3.5) + rnd.uniform(-0.4, 0.4)
		vy = rnd.uniform(1.2, 3.2)
		vz = rnd.uniform(0.2, 1.6)
		x = x0 + vx * t
		y = y0 + vy * t - 2.2 * t * t
		z = 0.3 + vz * t
		giro = rnd.uniform(-6, 6) * t + rnd.uniform(0, 6.28)
		tam = rnd.uniform(0.03, 0.1)
		apaga = max(0.0, 1.0 - t / DUR)
		lados = rnd.choice((3, 4, 4, 5))
		b = rnd.uniform(0.75, 1.1)
		col = (0.82 * b * apaga, 0.46 * b * apaga, 0.27 * b * apaga, 1.0)
		poly = scriptOp.appendPoly(lados, closed=True, addPoints=True)
		for j in range(lados):
			a = giro + 6.283 * j / lados + rnd.uniform(-0.4, 0.4)
			r = tam * rnd.uniform(0.6, 1.2)
			p = poly[j].point
			p.P = (x + math.cos(a) * r, y + math.sin(a) * r, z)
			k = 0.55 + 0.6 * ((j * 37 + i) % 5) / 4.0
			p.Cd = (col[0] * k, col[1] * k, col[2] * k, 1.0)
	return
'''

# ---------------------------------------------------------------- particulas (polen / agua suspendida)
COD_PART = r'''import math, random
R = '__R__'
N = 90
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.pointAttribs.create('Cd')
	e = op(R + '/estado')
	t = absTime.seconds
	vivas = int(N * (0.25 + 0.75 * min(1.0, e['crec'].eval())))
	for i in range(vivas):
		rnd = random.Random(i)
		x = rnd.uniform(-3.0, 3.0) + math.sin(t * 0.3 + i) * 0.12
		y = (rnd.uniform(0, 3.6) + t * rnd.uniform(0.03, 0.09)) % 3.6
		s = rnd.uniform(0.004, 0.01) * (0.6 + 0.4 * math.sin(t * 2 + i))
		col = (0.9, 0.9, 0.9, 1.0) if rnd.random() < 0.65 else (1.0, 0.08, 0.08, 1.0)
		z = rnd.uniform(-0.6, 0.6)
		poly = scriptOp.appendPoly(4, closed=True, addPoints=True)
		for j, (u, v) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
			p = poly[j].point
			p.P = (x + u * s, y + v * s, z)
			p.Cd = col
	return
'''

# ---------------------------------------------------------------- serial del ESP32
COD_SERIAL = r'''def onReceive(dat, rowIndex, message, byteData):
	try:
		v = float(message.strip().split(',')[0])
	except Exception:
		return
	op('__R__/sensor').par.value0 = max(0.0, min(1.0, v))
	return
'''


# ---------------------------------------------------------------- datos de tracking (desde Blender) + seleccion de blobs
COD_TRACK_DATOS = r'''import json, math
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
_num = {}
def blobs(idx, t):
	# blobs que aparecen y se van (como el blob tracking del video): cada uno vive ~1-2 s y vuelve a salir despues
	if not _num:
		for n, p in enumerate(sorted(datos()['puntos'], key=lambda q: (q['f'], q['id']))):
			_num[p['id']] = n + 1
	out = []
	for p in datos()['puntos']:
		i = p['id']
		if idx < p['f'] or _h(i, 1) > 0.32:
			continue
		periodo = 2.4 + 3.2 * _h(i, 7)
		dur = periodo * (0.2 + 0.22 * _h(i, 8))
		fase = (t + _h(i, 9) * periodo) % periodo
		if fase > dur:
			continue
		u = fase / dur
		k = max(0.0, min(1.0, u / 0.12, (1 - u) / 0.1))
		k = 1 - (1 - k) ** 3
		wpx = (22 + 64 * _h(i, 2) ** 1.6) * (0.75 if p['tipo'] == 'flor' else 1.0)
		hpx = wpx * (0.5 + 0.75 * _h(i, 3))
		jx = math.sin(t * 9 + i) * 1.5 + (_h(i, 4) - 0.5) * 22
		jy = math.cos(t * 7 + i * 1.7) * 1.5 + (_h(i, 5) - 0.5) * 22
		out.append(dict(id=i, x=p['x'] + jx / 1280.0, y=p['y'] + jy / 720.0, w=wpx * k / 1280.0, h=hpx * k / 720.0,
		                lleno=_h(i, 6) < 0.3, f=p['f'], n=_num[i], k=k))
	out.sort(key=lambda b: b['n'])
	return out
'''

# ---------------------------------------------------------------- blob tracking: rectangulos rojos/blancos + lineas blancas
COD_TRAZOS = r'''import math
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
			if min(a['k'], b['k']) > 0.5 and math.hypot((a['x'] - b['x']) * A, a['y'] - b['y']) < 0.55:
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
'''

# ---------------------------------------------------------------- mascara de los blobs rellenos (se ven en negativo)
COD_RELLENO = r'''R = '__R__'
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
'''

# ---------------------------------------------------------------- numeros de los blobs (Text TOP con tabla de especificacion)
COD_ETIQUETAS = r'''R = '__R__'
def onCook(scriptOp):
	scriptOp.clear()
	scriptOp.appendRow(['text', 'x', 'y'])
	if not op(R + '/controles').par.Tracking.eval():
		return
	T = op(R + '/tracking_datos').module
	W, H = __W__, __H__
	for b in T.blobs(T.indice(op(R + '/estado')['pos'].eval()), absTime.seconds):
		if b['k'] < 0.6 or b['w'] * W < 14:
			continue
		scriptOp.appendRow([str(b['n']), int((b['x'] + b['w'] / 2) * W - 6), int((b['y'] + b['h'] / 2) * H - 22)])
	return
'''

COD_HUD = r'''R = '__R__'
def onCook(scriptOp):
	e = op(R + '/estado')
	L = op(R + '/logica').module
	T = op(R + '/tracking_datos').module
	idx = T.indice(e['pos'].eval())
	d = T.datos()
	vivos = len(T.blobs(idx, absTime.seconds))
	ramas = sum(1 for r in d['ramas'] if idx > r['f0'])
	fase = {'crece': 'SURGE' if e['grieta'].eval() < 0.05 else 'SE FRAGMENTA', 'roto': 'SE ROMPE', 'muere': 'SE SECA'}[L.S['fase']]
	scriptOp.text = ('SUMERGENTES // FLORERO 01\n'
	                 'NIVEL AGUA   %5.1f %%\n'
	                 'CRECIMIENTO  %5.1f %%\n'
	                 'RAMAS        %3d\n'
	                 'BLOBS        %3d\n'
	                 'ESTADO       %s') % (e['nivel'].eval() * 100, e['crec'].eval() * 100, ramas, vivos, fase)
	return
'''

# ---------------------------------------------------------------- logica: surge -> se fragmenta -> se rompe
COD_LOGICA = r'''import math
R = '__R__'
S = {'sim': 0.0, 'fase': 'crece', 't': 0.0, 'prev': 0.0, 'flash': 0.0}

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
	D = op(R + '/tracking_datos').module.datos()
	FC = (D['crece'] - 1.0) / (D['frames'] - 1.0)          # parte de la secuencia que es crecimiento (sin flores)
	vel_c = c.par.Velocidad.eval()

	if S['fase'] == 'crece':
		obj, vel = min(1.0, nivel / lleno), 1.8
		if nivel >= lleno and crec > 0.97:
			S['fase'] = 'roto'; S['t'] = 0.0; S['flash'] = 1.0
	elif S['fase'] == 'roto':
		obj, vel = 1.0, 1.8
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
		pos = max(0.0, pos - dt * 0.12 * vel_c)          # se devuelve (~8 s)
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
	pp = pg.appendStr('Puerto', label='Puerto ESP32 (COM)')[0]; pp.val = 'COM5'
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
	setmenu(arb, 'indexunit', 'fraction')
	setp(arb, 'interp', True)
	setexpr(arb, 'index', "%s['pos'] * 0.9995" % E)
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

	# vaiven: el arbol (y su tracking) se mece desde la base del tronco, como con viento suave
	VAI = "(math.sin(absTime.seconds * 1.15) * 0.6 + math.sin(absTime.seconds * 2.9 + 1.3) * 0.2) * (1 - %s['seco'] * 0.7)" % E
	def vaiven(n, entrada, x, y):
		t = nodo(transformTOP, n, x, y)
		t.inputConnectors[0].connect(entrada)
		setexpr(t, 'rotate', VAI); setp(t, 'px', 0.5); setp(t, 'py', 0.0)
		return t
	hsv_v = vaiven('vaiven_arbol', hsv, 3.5, 5)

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
	setexpr(mg, 'colorg', "0.06 + %s['brillo'] * 0.35" % E)
	setexpr(mg, 'colorb', "0.05 + %s['brillo'] * 0.3" % E)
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
	setexpr(ms, 'colorr', "1.0 * " + pulso); setexpr(ms, 'colorg', "0.08 * " + pulso); setexpr(ms, 'colorb', "0.08 * " + pulso)
	g = geo('geoSemilla', 4, 11)
	sp = g.create(sphereSOP, 'esfera')
	setp(sp, 'radx', 0.04); setp(sp, 'rady', 0.04); setp(sp, 'radz', 0.04); setp(sp, 'ty', -0.25); setp(sp, 'tz', 0.2)
	sp.display = True; sp.render = True
	g.par.material = ms

	cam = nodo(cameraCOMP, 'cam', 6, 8)
	setp(cam, 'tx', 0.0); setp(cam, 'ty', 1.25); setp(cam, 'tz', 3.9)
	ren = nodo(renderTOP, 'render_efectos', 7, 8)
	setp(ren, 'camera', 'cam'); setp(ren, 'lights', ''); setp(ren, 'geometry', 'geoGrietas geoParticulas geoSemilla')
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

	g = geo('geoRelleno', 4, 14)
	d = g.create(textDAT, 'codigo'); d.text = COD_RELLENO.replace('__R__', RP)
	s = g.create(scriptSOP, 'script'); setp(s, 'callbacks', 'codigo'); s.display = True; s.render = True
	mr_ = nodo(constantMAT, 'mat_relleno', 5, 14)
	g.par.material = mr_
	renr = nodo(renderTOP, 'render_relleno', 7, 14)
	setp(renr, 'camera', 'cam_tracking'); setp(renr, 'lights', ''); setp(renr, 'geometry', 'geoRelleno')
	setmenu(renr, 'outputresolution', 'custom'); setp(renr, 'resolutionw', ANCHO); setp(renr, 'resolutionh', ALTO)
	setmenu(renr, 'antialias', '4'); setmenu(renr, 'cullface', 'neither'); setp(renr, 'bgcolora', 0.0)

	et = nodo(scriptDAT, 'etiquetas', 6, 15)
	de = dat('etiquetas_cod', COD_ETIQUETAS.replace('__W__', str(ANCHO)).replace('__H__', str(ALTO)), 5, 15)
	setp(et, 'callbacks', de.name)
	txt = nodo(textTOP, 'texto_tracking', 7, 15)
	setmenu(txt, 'outputresolution', 'custom'); setp(txt, 'resolutionw', ANCHO); setp(txt, 'resolutionh', ALTO)
	setp(txt, 'specdat', et.path); setp(txt, 'text', '')
	setp(txt, 'font', 'Courier New'); setp(txt, 'fontsizex', 19); setp(txt, 'fontsizey', 19)
	setp(txt, 'fontcolorr', 1.0); setp(txt, 'fontcolorg', 1.0); setp(txt, 'fontcolorb', 1.0); setp(txt, 'bgalpha', 0)
	setmenu(txt, 'alignx', 'left'); setmenu(txt, 'aligny', 'bottom')

	hud = nodo(scriptDAT, 'hud_texto', 6, 16)
	dh = dat('hud_cod', COD_HUD, 5, 16)
	setp(hud, 'callbacks', dh.name)
	ht = nodo(textTOP, 'hud', 7, 16)
	setmenu(ht, 'outputresolution', 'custom'); setp(ht, 'resolutionw', ANCHO); setp(ht, 'resolutionh', ALTO)
	setexpr(ht, 'text', "op('%s/hud_texto').text" % RP); setp(ht, 'font', 'Courier New'); setp(ht, 'fontsizex', 15); setp(ht, 'fontsizey', 15)
	setp(ht, 'fontcolorr', 1.0); setp(ht, 'fontcolorg', 1.0); setp(ht, 'fontcolorb', 1.0); setp(ht, 'bgalpha', 0)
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
		tabla.appendRow([0.0, 0.07, 0.004, 0.006, 1])
		tabla.appendRow([0.3, 0.012, 0.004, 0.005, 1])
		tabla.appendRow([1.0, 0.0, 0.0, 0.0, 1])
	except Exception as ex:
		errores.append('fondo: %s' % ex)

	c1 = nodo(overTOP, 'arbol_sobre_fondo', 4, 5)
	c1.inputConnectors[0].connect(hsv_v); c1.inputConnectors[1].connect(fondo)
	c2 = nodo(overTOP, 'con_efectos', 8, 6)
	c2.inputConnectors[0].connect(ren); c2.inputConnectors[1].connect(c1)
	umb = nodo(levelTOP, 'umbral', 8, 4)
	umb.inputConnectors[0].connect(c2)
	setp(umb, 'blacklevel', 0.5)
	setexpr(umb, 'brightness1', "0.35 + %s['brillo'] * 1.2" % E)
	bl = nodo(blurTOP, 'bloom', 9, 4); bl.inputConnectors[0].connect(umb); setp(bl, 'size', 30)
	c3 = nodo(addTOP, 'con_bloom', 9, 6); c3.inputConnectors[0].connect(c2); c3.inputConnectors[1].connect(bl)
	neg = nodo(levelTOP, 'negativo', 9, 10); neg.inputConnectors[0].connect(c3); setp(neg, 'invert', 1.0)
	gris = nodo(hsvadjustTOP, 'negativo_gris', 9, 11); gris.inputConnectors[0].connect(neg); setp(gris, 'saturationmult', 0.0)
	cut = nodo(multiplyTOP, 'negativo_en_blobs', 10, 10)
	cut.inputConnectors[0].connect(gris); cut.inputConnectors[1].connect(vaiven('vaiven_relleno', renr, 8, 10))
	c3b = nodo(overTOP, 'con_negativo', 10, 9); c3b.inputConnectors[0].connect(cut); c3b.inputConnectors[1].connect(c3)
	c4 = nodo(overTOP, 'con_tracking', 10, 8); c4.inputConnectors[0].connect(vaiven('vaiven_tracking', rent, 8, 9)); c4.inputConnectors[1].connect(c3b)
	c5 = nodo(overTOP, 'con_texto', 10, 10); c5.inputConnectors[0].connect(vaiven('vaiven_texto', txt, 8, 11)); c5.inputConnectors[1].connect(c4)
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
try:
	with open('C:/td_puente/log_arbol.txt', 'w') as f:
		f.write('OK' + chr(10) + chr(10).join(errores))
except Exception:
	pass
for _e in errores:
	print('aviso:', _e)
print('FLORERO ARBOL listo.', len(errores), 'avisos')
