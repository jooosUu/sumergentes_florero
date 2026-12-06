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
		_rama(rnd, out, (x0, -0.32, 0.3), ang, rnd.uniform(0.7, 1.3), 8, 0.03, 1, rnd.uniform(0, 0.3), 0.0, 0.0, cfg, 'grietas')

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
		col = (0.35, 0.85, 0.75, 1.0) if rnd.random() < 0.7 else (1.0, 0.75, 0.4, 1.0)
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
