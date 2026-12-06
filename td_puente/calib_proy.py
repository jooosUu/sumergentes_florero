# Calibracion automatica proyector <-> Kinect (corre dentro de TD via el puente)
# 1) proyecta puntos de uno en uno y los busca en la camara a color
# 2) toma la nube de puntos de color (XYZ por pixel) -> posicion 3D de cada punto
# 3) toma la nube de puntos de profundidad -> rayos por pixel de profundidad (para usar en vivo)
# 4) DLT: matriz 3x4 de XYZ (camara Kinect) -> pixel de la salida 1280x720
import numpy as np, cv2, json
R = op('/project1/florero_kinect')
K = R.op('kinect')
SAL = R.op('salida')
W, H = 1280, 720
LOG = []
def log(s): LOG.append(str(s))

pat = R.op('patron')
if pat is None:
	pat = R.create(scriptTOP, 'patron')
	pat.nodeX, pat.nodeY = SAL.nodeX - 200, SAL.nodeY - 300
cb = pat.par.callbacks.eval()
if cb is None:
	cb = R.create(textDAT, 'patron_cod'); pat.par.callbacks = cb
cb.text = '''import numpy as np, cv2
def onCook(scriptOp):
	d = op('/project1/florero_kinect').fetch('cal_dot', None)
	img = np.zeros((720, 1280, 4), np.float32); img[..., 3] = 1.0
	if d is not None:
		cv2.circle(img, (int(d[0]), int(d[1])), int(d[2]), (1.0, 1.0, 1.0, 1.0), -1, cv2.LINE_AA)
	scriptOp.copyNumpyArray(img)
	return
'''

PUNTOS = [(x, y) for y in np.linspace(0.1, 0.9, 5) for x in np.linspace(0.08, 0.92, 7)]
RAD = 22
ESPERA = 22
est = {'k': 0, 'fase': 'negro', 'B': None, 'obs': []}

def poner(d):
	R.store('cal_dot', d); pat.cook(force=True)

def esperar_imagen(img, alto, sig, intentos=120):
	# cambia el tipo de imagen y espera a que lleguen cuadros nuevos validos
	K.par.image = img
	st = {'n': 0, 'prev': None}
	def g():
		st['n'] += 1
		a = K.numpyArray()
		ok = a.shape[0] == alto and np.abs(a[..., :3]).max() > 0
		if ok and st['prev'] is not None and np.abs(a - st['prev']).max() > 0:
			sig(a.copy()); return
		st['prev'] = a.copy() if ok else None
		if st['n'] > intentos:
			log('FALLO esperando %s' % img); sig(None); return
		run("args[0]()", g, delayFrames=4)
	run("args[0]()", g, delayFrames=8)

def gris():
	return K.numpyArray()[..., :3].astype(np.float32).sum(axis=2) / 3.0

def inicio():
	SAL.inputConnectors[0].connect(pat)
	poner(None)
	K.par.remap = False
	esperar_imagen('color', 720, lambda a: run("args[0]()", paso, delayFrames=30))

def frescos(n, sig):
	# junta n cuadros a color DISTINTOS (el Kinect a veces repite cuadros) y entrega el promedio
	st = {'acc': [], 'prev': None, 'tries': 0}
	def g():
		st['tries'] += 1
		a = gris()
		if st['prev'] is None or np.abs(a - st['prev']).max() > 0:
			if st['prev'] is not None: st['acc'].append(a)
			st['prev'] = a
		if len(st['acc']) >= n or st['tries'] > 200:
			sig(np.mean(st['acc'], 0) if st['acc'] else a); return
		run("args[0]()", g, delayFrames=2)
	g()

def paso():
	k = est['k']
	def con_negro(B):
		est['B'] = B
		x, y = PUNTOS[k]
		poner((x * W, y * H, RAD))
		run("args[0]()", lambda: frescos(3, con_punto), delayFrames=ESPERA)
	def con_punto(D):
		dif = cv2.GaussianBlur(D - est['B'], (0, 0), 2)
		mx = float(dif.max())
		x, y = PUNTOS[k]
		if mx > 0.06:
			i0, j0 = np.unravel_index(int(dif.argmax()), dif.shape)
			ii, jj = np.nonzero(dif > mx * 0.5)
			cerca = (np.abs(ii - i0) < 40) & (np.abs(jj - j0) < 40)
			ii, jj = ii[cerca], jj[cerca]
			wts = dif[ii, jj]
			est['obs'].append({'p': [x * W, y * H], 'u': float((jj * wts).sum() / wts.sum()), 'v': float((ii * wts).sum() / wts.sum()), 'n': int(len(ii)), 'mx': mx})
		else:
			log('punto %d no visto (mx=%.3f)' % (k, mx))
		poner(None)
		est['k'] += 1
		if est['k'] >= len(PUNTOS):
			esperar_imagen('colorpointcloud', 720, con_cpc)
			return
		run("args[0]()", paso, delayFrames=ESPERA)
	frescos(3, con_negro)

def con_cpc(cpc):
	est['cpc'] = cpc
	esperar_imagen('depthpointcloud', 424, con_dpc)

def con_dpc(dpc):
	est['dpc'] = dpc
	esperar_imagen('depth', 424, resolver)

def dlt(X, P):
	A = []
	for (a, b, c), (x, y) in zip(X, P):
		Xh = [a, b, c, 1.0]
		A.append(Xh + [0, 0, 0, 0] + [-x * t for t in Xh])
		A.append([0, 0, 0, 0] + Xh + [-y * t for t in Xh])
	_, _, vt = np.linalg.svd(np.array(A))
	return vt[-1].reshape(3, 4)

def proyectar(M, X):
	q = np.c_[X, np.ones(len(X))] @ M.T
	return q[:, :2] / q[:, 2:3]

def resolver(dep):
	SAL.inputConnectors[0].connect(R.op('con_hud'))
	cpc = est.get('cpc'); dpc = est.get('dpc')
	if cpc is None or dpc is None or dep is None:
		log('FALLO: faltan nubes de puntos'); return guardar_log()
	# rayos por pixel de profundidad + escala depth->metros
	Z = dpc[..., 2]; d = dep[..., 0]
	ok = (Z > 0.3) & (Z < 20) & (d > 0)
	escala = float(np.median(Z[ok] / d[ok]))
	rx = np.where(ok, dpc[..., 0] / np.where(ok, Z, 1), np.nan)
	ry = np.where(ok, dpc[..., 1] / np.where(ok, Z, 1), np.nan)
	hh, ww = d.shape
	ii, jj = np.nonzero(ok)
	fx = np.polyfit(jj, rx[ok], 1); fy = np.polyfit(ii, ry[ok], 1)
	jg, ig = np.meshgrid(np.arange(ww), np.arange(hh))
	rx = np.where(np.isnan(rx), np.polyval(fx, jg), rx).astype(np.float32)
	ry = np.where(np.isnan(ry), np.polyval(fy, ig), ry).astype(np.float32)
	np.save(r'C:/td_puente/rayos.npy', np.stack([rx, ry], -1))
	R.store('cal_rayos', np.stack([rx, ry], -1))
	X, P = [], []
	for o in est['obs']:
		i, j = int(round(o['v'])), int(round(o['u']))
		win = cpc[max(0, i - 2):i + 3, max(0, j - 2):j + 3, :3].reshape(-1, 3)
		win = win[(win[:, 2] > 0.3) & (win[:, 2] < 20)]
		if len(win) < 4:
			log('sin 3D en %s' % o['p']); continue
		X.append(np.median(win, 0)); P.append(o['p'])
	X = np.array(X); P = np.array(P)
	log('puntos con 3D: %d de %d (escala depth->m = %.3f)' % (len(X), len(PUNTOS), escala))
	if len(X) < 8:
		log('FALLO: pocos puntos'); return guardar_log()
	mu, sd = X.mean(0), X.std(0) + 1e-9
	T = np.diag(list(1 / sd) + [1.0]); T[:3, 3] = -mu / sd
	Xn = (X - mu) / sd
	rng = np.random.default_rng(1)
	mejor = None
	for it in range(3000):
		idx = rng.choice(len(X), 7, replace=False)
		try: Mn = dlt(Xn[idx], P[idx])
		except Exception: continue
		e = np.linalg.norm(proyectar(Mn, Xn) - P, axis=1)
		inl = e < 12.0
		if mejor is None or inl.sum() > mejor.sum(): mejor = inl
	usar = mejor
	for it in range(3):
		Mn = dlt(Xn[usar], P[usar])
		e = np.linalg.norm(proyectar(Mn, Xn) - P, axis=1)
		usar = e < 12.0
	Mn = dlt(Xn[usar], P[usar])
	e = np.linalg.norm(proyectar(Mn, Xn) - P, axis=1)
	M = Mn @ T
	log('usados %d, error medio %.1f px, max %.1f px (salida 1280x720)' % (usar.sum(), e[usar].mean(), e[usar].max()))
	log('Z de los puntos: %.2f .. %.2f m' % (X[:, 2].min(), X[:, 2].max()))
	R.store('cal_M', M.tolist()); R.store('cal_escala', escala)
	json.dump({'M': M.tolist(), 'escala': escala, 'obs': est['obs'], 'X': X.tolist(), 'err': e.tolist()}, open(r'C:/td_puente/cal_M.json', 'w'))
	guardar_log()

def guardar_log():
	open(r'C:/td_puente/q_out.txt', 'w', encoding='utf-8').write('\n'.join(LOG) or 'ok')

inicio()
