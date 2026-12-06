# Escaneo con luz estructurada (codigo Gray) -> silueta exacta del jarron en pixeles del proyector.
# Corre dentro de TD (puente). Resultado: R.store('sil_escaneo', poligono 1280x720 fila0=abajo) + imagenes en C:/td_puente/esc_*.png
import numpy as np, cv2, json
R = op('/project1/florero_kinect'); K = R.op('kinect'); SAL = R.op('salida'); c = R.op('controles')
S = R.op('logica').module.S
W, H = 1280, 720
NBX, NBY = 11, 10
LOG = []
def log(s): LOG.append(str(s))
est = {}

pat = R.op('patron')
if pat is None:
	pat = R.create(scriptTOP, 'patron')
cb = pat.par.callbacks.eval()
if cb is None:
	cb = R.create(textDAT, 'patron_cod'); pat.par.callbacks = cb
cb.text = '''import numpy as np
def onCook(scriptOp):
	img = op('/project1/florero_kinect').fetch('cal_img', None)
	if img is None:
		img = np.zeros((720, 1280), np.float32)
	out = np.zeros((720, 1280, 4), np.float32)
	out[..., 0] = img; out[..., 1] = img; out[..., 2] = img; out[..., 3] = 1.0
	scriptOp.copyNumpyArray(out)
	return
'''
xs = np.arange(W); ys = np.arange(H)
gx = xs ^ (xs >> 1); gy = ys ^ (ys >> 1)
PATS = [('negro', None), ('blanco', None)]
for b in range(NBX - 1, -1, -1):
	PATS += [('x%d' % b, 0), ('x%d' % b, 1)]
for b in range(NBY - 1, -1, -1):
	PATS += [('y%d' % b, 0), ('y%d' % b, 1)]

def imagen(nombre, inv):
	if nombre == 'negro': return np.zeros((H, W), np.float32)
	if nombre == 'blanco': return np.ones((H, W), np.float32)
	b = int(nombre[1:])
	if nombre[0] == 'x': fila = ((gx >> b) & 1).astype(np.float32); img = np.tile(fila, (H, 1))
	else: col = ((gy >> b) & 1).astype(np.float32); img = np.tile(col[:, None], (1, W))
	return 1.0 - img if inv else img

NIVEL = 0.35   # brillo de las franjas: la ceramica clara satura la camara a 100%
def poner(img):
	R.store('cal_img', img * NIVEL); pat.cook(force=True)

def esperar_imagen(img, alto, sig, intentos=150):
	K.par.image = img
	st = {'n': 0, 'prev': None}
	def g():
		st['n'] += 1
		a = K.numpyArray()
		ok = a.shape[0] == alto and np.abs(a[..., :3]).max() > 0
		if ok and st['prev'] is not None and np.abs(a - st['prev']).max() > 0:
			sig(a.copy()); return
		st['prev'] = a.copy() if ok else None
		if st['n'] > intentos: log('FALLO esperando %s' % img); sig(None); return
		run("args[0]()", g, delayFrames=4)
	run("args[0]()", g, delayFrames=8)

def frescos(n, sig):
	st = {'acc': [], 'prev': None, 't': 0}
	def g():
		st['t'] += 1
		a = K.numpyArray()[..., :3].astype(np.float32)
		if a.shape[0] != H:
			st['prev'] = None
			if st['t'] > 800:
				log('camara en otro modo'); sig(np.zeros((H, W, 3), np.float32)); return
			run("args[0]()", g, delayFrames=2); return
		if st['prev'] is None or np.abs(a - st['prev']).max() > 0:
			if st['prev'] is not None: st['acc'].append(a)
			st['prev'] = a
		if len(st['acc']) >= n or (st['t'] > 200 and st['acc']):
			sig(np.mean(st['acc'], 0)); return
		if st['t'] > 800:
			log('sin cuadros de camara'); sig(np.zeros((H, W, 3), np.float32)); return
		run("args[0]()", g, delayFrames=2)
	g()

# ---------- 1) zona 3D del jarron desde la profundidad (vs base vacia)
def zona_jarron(arr):
	a = arr[..., 0].astype(np.float32); ref = S['ref']
	rayos = R.fetch('cal_rayos'); esc = R.fetch('cal_escala')
	h, w = a.shape
	m = ((np.abs(a - ref) > c.par.Umbral.eval()) & (a > 0) & (ref > 0)).astype(np.uint8)
	m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
	x0 = int((c.par.Roix.eval() - c.par.Roiw.eval()) * w); x1 = int((c.par.Roix.eval() + c.par.Roiw.eval()) * w)
	y0 = int((c.par.Roiy.eval() - c.par.Roih.eval()) * h); y1 = int((c.par.Roiy.eval() + c.par.Roih.eval()) * h)
	zona = np.zeros_like(m); zona[max(0, y0):y1, max(0, x0):x1] = 1
	n, lab, st, _ = cv2.connectedComponentsWithStats(m * zona, 8)
	k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
	ii, jj = np.nonzero(lab == k)
	Z = a[ii, jj] * esc; X = rayos[ii, jj, 0] * Z; Y = rayos[ii, jj, 1] * Z
	est['zona'] = dict(xc=float(np.median(X)), zc=float(np.median(Z)), r=float((np.percentile(X, 98) - np.percentile(X, 2)) / 2),
	                   ymin=float(np.percentile(Y, 1)), ymax=float(np.percentile(Y, 99)))
	log('jarron 3D: %s' % {k2: round(v, 3) for k2, v in est['zona'].items()})

def inicio():
	SAL.inputConnectors[0].connect(R.op('con_hud'))
	esperar_imagen('depth', 424, inicio2)

def inicio2(arr):
	try:
		zona_jarron(arr)
	except Exception:
		import traceback
		open(r'C:/td_puente/q_out.txt', 'w').write('ERROR zona ' + traceback.format_exc()); return
	SAL.inputConnectors[0].connect(pat)
	poner(np.zeros((H, W), np.float32))
	K.par.remap = False
	esperar_imagen('colorpointcloud', 720, con_cpc)

def con_cpc(cpc):
	est['cpc'] = cpc
	esperar_imagen('color', 720, lambda a: run("args[0]()", lambda: paso(0), delayFrames=30))

def paso(k):
	nombre, inv = PATS[k]
	poner(imagen(nombre, inv))
	def guardar(img):
		try:
			_guardar(img)
		except Exception:
			import traceback
			open(r'C:/td_puente/q_out.txt', 'w').write(chr(10).join(LOG) + chr(10) + 'ERROR en %s/%s: ' % (k, nombre) + traceback.format_exc())
	def _guardar(img):
		g = img.mean(2)
		if nombre in ('negro', 'blanco'):
			est[nombre] = img
		elif inv == 0:
			est['pos'] = g
		else:
			d = est['pos'] - g
			est.setdefault('bits', {})[nombre] = (d > 0, np.abs(d))
		if k + 1 < len(PATS): run("args[0]()", lambda: paso(k + 1), delayFrames=4)
		else: decodificar()
	run("args[0]()", lambda: frescos(2, guardar), delayFrames=22)

def gray_a_bin(gr, nb):
	b = gr.copy(); s = gr >> 1
	while s.any():
		b ^= s; s >>= 1
	return b

def decodificar():
	try:
		_decodificar()
	except Exception:
		import traceback
		open(r'C:/td_puente/q_out.txt', 'w').write(chr(10).join(LOG) + chr(10) + 'ERROR ' + traceback.format_exc())

def _decodificar():
	poner(np.zeros((H, W), np.float32))
	K.par.image = 'depth'
	SAL.inputConnectors[0].connect(R.op('con_hud'))
	Bk = est['negro'].mean(2); Wt = est['blanco'].mean(2)
	luz = Wt - Bk
	conf = np.full((H, W), 9.0, np.float32)
	gxv = np.zeros((H, W), np.int32); gyv = np.zeros((H, W), np.int32)
	for b in range(NBX):
		bit, cf = est['bits']['x%d' % b]; gxv |= bit.astype(np.int32) << b; conf = np.minimum(conf, cf)
	for b in range(NBY):
		bit, cf = est['bits']['y%d' % b]; gyv |= bit.astype(np.int32) << b; conf = np.minimum(conf, cf)
	px = gray_a_bin(gxv, NBX); py = gray_a_bin(gyv, NBY)
	valido = (luz > 0.04) & (conf > 0.02) & (px < W) & (py < H)
	log('pixeles de camara iluminados por el proyector: %d (validos %.0f%%)' % ((luz > 0.04).sum(), 100 * valido.sum() / max(1, (luz > 0.04).sum())))
	np.save(r'C:/td_puente/esc_px.npy', np.stack([px, py, valido], -1).astype(np.int32))
	# ---------- 2) segmentar el jarron en la camara: zona 3D + color (GrabCut)
	z = est['zona']; cpc = est['cpc']
	X, Y, Z = cpc[..., 0], cpc[..., 1], cpc[..., 2]
	ok3 = (Z > 0.3) & (Z < 20)
	cand = ok3 & (np.abs(X - z['xc']) < z['r'] * 1.25) & (np.abs(Z - z['zc']) < max(0.05, z['r'] * 1.3)) & (Y > z['ymin'] - 0.03) & (Y < z['ymax'] + 0.02)
	cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
	n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
	k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
	cand = (lab == k).astype(np.uint8)
	col = np.clip(est['negro'] * 0.5 + est['blanco'] * 0.5, 0, 1)
	col8 = (col[..., ::-1] * 255).astype(np.uint8).copy()
	gm = np.full((H, W), cv2.GC_BGD, np.uint8)
	gm[cv2.dilate(cand, np.ones((25, 25), np.uint8)) > 0] = cv2.GC_PR_BGD
	gm[cand > 0] = cv2.GC_PR_FGD
	gm[cv2.erode(cand, np.ones((9, 9), np.uint8)) > 0] = cv2.GC_FGD
	bg = np.zeros((1, 65), np.float64); fg = np.zeros((1, 65), np.float64)
	cv2.grabCut(col8, gm, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
	jar = ((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD)).astype(np.uint8)
	n, lab, st, _ = cv2.connectedComponentsWithStats(jar, 8)
	k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); jar = (lab == k).astype(np.uint8)
	jar = cv2.morphologyEx(jar, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
	cv2.imwrite(r'C:/td_puente/esc_camara.png', np.flipud(np.where(jar[..., None] > 0, col8, col8 // 4)))
	# ---------- 3) llevar el jarron al proyector: cada pixel de camara -> su pixel de proyector
	sel = (jar > 0) & valido
	log('pixeles del jarron en camara: %d, con codigo valido: %d' % (jar.sum(), sel.sum()))
	pm = np.zeros((H, W), np.uint8)
	pm[py[sel], px[sel]] = 1
	# rellenar huecos (la camara ve el jarron con menos pixeles que el proyector)
	pm = cv2.morphologyEx(pm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
	n, lab, st, _ = cv2.connectedComponentsWithStats(pm, 8)
	k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); pm = (lab == k).astype(np.uint8)
	cs, _ = cv2.findContours(pm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
	ct = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
	ct = cv2.approxPolyDP(ct.reshape(-1, 1, 2), 1.0, True)[:, 0, :]
	R.store('sil_escaneo', ct.astype(np.float64))
	cv2.imwrite(r'C:/td_puente/esc_proyector.png', np.flipud(pm * 255))
	json.dump(ct.tolist(), open(r'C:/td_puente/sil_escaneo.json', 'w'))
	log('silueta en proyector: %d puntos, x %d..%d, y %d..%d' % (len(ct), ct[:, 0].min(), ct[:, 0].max(), ct[:, 1].min(), ct[:, 1].max()))
	open(r'C:/td_puente/q_out.txt', 'w', encoding='utf-8').write('\n'.join(LOG))

try:
	inicio()
except Exception:
	import traceback
	open(r'C:/td_puente/q_out.txt', 'w').write('ERROR ' + traceback.format_exc())
