# Refinamiento en lazo cerrado de la silueta (solo Kinect).
# Usa lo que dejaron escaneo_luz.py + decodificar2.py en el puente: est, jar, coef, base, px, py, valido.
# Cada vuelta: proyecta la mascara en blanco, la camara busca luz FUERA del jarron (se quita) y jarron SIN luz (se agrega).
import numpy as np, cv2, json
R = op('/project1/florero_kinect'); K = R.op('kinect'); SAL = R.op('salida'); c = R.op('controles')
W, H = 1280, 720
VUELTAS = 5
LZ = []
lz = {'i': 0}

jarc = jar.copy()
jar_in = cv2.erode(jarc, np.ones((5, 5), np.uint8)) > 0     # seguro jarron
jar_out = cv2.dilate(jarc, np.ones((5, 5), np.uint8)) > 0   # seguro NO jarron fuera de esto

# mapa camara->proyector para el FONDO alrededor del jarron (respaldo): homografia con los codigos gruesos
banda = (cv2.dilate(jarc, np.ones((121, 121), np.uint8)) > 0) & ~(cv2.dilate(jarc, np.ones((9, 9), np.uint8)) > 0) & valido
ii, jj = np.nonzero(banda)
Hf, inl = cv2.findHomography(np.stack([jj, ii], 1).astype(np.float32), np.stack([px[ii, jj], py[ii, jj]], 1).astype(np.float32), cv2.RANSAC, 10.0)
LZ.append('fondo: %d pixeles, homografia con %d inliers' % (len(ii), int(inl.sum())))

def a_proy_fondo(j, i):
	q = np.stack([j, i, np.ones_like(j)], 1).astype(np.float64) @ Hf.T
	return q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]
def a_proy_jarron(j, i):
	u = (j - 640.0) / 640.0; v = (i - 360.0) / 360.0
	A = base(u, v)
	return A @ coef[0], A @ coef[1]

# mascara actual en pixeles del proyector
pm = np.zeros((H, W), np.uint8)
cv2.fillPoly(pm, [np.round(np.array(json.load(open(r'C:/td_puente/sil_escaneo_original.json')))).astype(np.int32)], 1)
c.par.Mborde = 0; c.par.Mx = 0; c.par.My = 0; c.par.Mesc = 1

def publicar():
	cs, _ = cv2.findContours(pm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
	ct = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 0.7, True)[:, 0, :].astype(np.float64)
	R.store('sil_escaneo', ct)
	m = R.op('mascara_jarron')
	for _ in range(25): m.cook(force=True)      # la mascara se suaviza en el tiempo: forzar que llegue
	return ct

def leer(sig):
	def g(img):
		sig(img.mean(2))
	run("args[0]()", lambda: frescos(2, g), delayFrames=45)

def inicio():
	c.par.Mprueba = False
	SAL.inputConnectors[0].connect(pat)
	R.store('cal_img', np.zeros((H, W), np.float32)); pat.cook(force=True)
	esperar_imagen('color', 720, lambda a: leer(con_oscuro))

def con_oscuro(D):
	lz['D'] = D
	vuelta()

def vuelta():
	publicar()
	c.par.Mprueba = True          # la logica conecta salida <- mascara_jarron
	leer(con_luz)

def con_luz(L):
	try:
		_con_luz(L)
	except Exception:
		import traceback
		open(r'C:/td_puente/q_out.txt', 'w').write(chr(10).join(LZ) + chr(10) + 'ERROR ' + traceback.format_exc())

def _con_luz(L):
	global pm
	lit = (L - lz['D']) > 0.10
	lit = cv2.morphologyEx(lit.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
	fuera = lit & ~jar_out                    # luz donde no hay jarron
	cerca = cv2.dilate(jarc, np.ones((61, 61), np.uint8)) > 0
	fuera &= cerca                            # solo cerca del jarron (lo lejano es reflejo/ruido)
	falta = jar_in & ~lit                     # jarron sin luz
	LZ.append('vuelta %d: luz fuera=%d px camara, jarron sin luz=%d px camara' % (lz['i'], fuera.sum(), falta.sum()))
	if lz['i'] >= VUELTAS:
		terminar(); return
	quitar = np.zeros((H, W), np.uint8); poner_ = np.zeros((H, W), np.uint8)
	ii, jj = np.nonzero(fuera)
	if len(ii):
		x, y = a_proy_fondo(jj, ii)
		for a, b in zip(np.round(x).astype(int), np.round(y).astype(int)):
			if 0 <= a < W and 0 <= b < H: cv2.circle(quitar, (a, b), 3, 1, -1)
	ii, jj = np.nonzero(falta)
	if len(ii):
		x, y = a_proy_jarron(jj, ii)
		for a, b in zip(np.round(x).astype(int), np.round(y).astype(int)):
			if 0 <= a < W and 0 <= b < H: cv2.circle(poner_, (a, b), 2, 1, -1)
	pm = ((pm > 0) & ~(quitar > 0) | (poner_ > 0)).astype(np.uint8)
	pm = cv2.morphologyEx(pm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
	n, lab, st, _ = cv2.connectedComponentsWithStats(pm, 8)
	k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); pm = (lab == k).astype(np.uint8)
	cv2.imwrite(r'C:/td_puente/lazo_%d.png' % lz['i'], np.flipud(np.dstack([fuera * 255, lit * 120, falta * 255]).astype(np.uint8))[100:560, 300:900])
	lz['i'] += 1
	vuelta()

def terminar():
	ct = publicar()
	json.dump(ct.tolist(), open(r'C:/td_puente/sil_escaneo.json', 'w'))
	K.par.image = 'depth'
	c.par.Mprueba = False
	SAL.inputConnectors[0].connect(R.op('con_hud'))
	open(r'C:/td_puente/q_out.txt', 'w', encoding='utf-8').write(chr(10).join(LZ))

inicio()
