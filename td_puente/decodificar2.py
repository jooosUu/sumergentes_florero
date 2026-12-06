# Re-decodifica el escaneo (usa 'est' que dejo escaneo_luz.py en el puente) con bits gruesos + ajuste polinomico
import numpy as np, cv2, json
R = op('/project1/florero_kinect')
W, H = 1280, 720
BMIN = 4
L = []
def cod(eje, nb):
	g = np.zeros((H, W), np.int32); conf = np.full((H, W), 9.0, np.float32)
	for b in range(BMIN, nb):
		bit, cf = est['bits']['%s%d' % (eje, b)]
		g |= bit.astype(np.int32) << b; conf = np.minimum(conf, cf)
	bn = g.copy(); s = g >> 1
	while s.any():
		bn ^= s; s >>= 1
	bn = (bn >> BMIN) << BMIN
	return bn.astype(np.float32) + (2 ** BMIN - 1) / 2.0, conf
px, cx = cod('x', 11); py, cy = cod('y', 10)
luz = est['blanco'].mean(2) - est['negro'].mean(2)
valido = (luz > 0.04) & (cx > 0.025) & (cy > 0.025)
L.append('validos (bits>=%d): %.0f%% de los iluminados' % (BMIN, 100 * valido.sum() / max(1, (luz > 0.04).sum())))

# mascara del jarron en camara: se recalcula igual que en el escaneo
z = est['zona']; cpc = est['cpc']
X, Y, Z = cpc[..., 0], cpc[..., 1], cpc[..., 2]
ok3 = (Z > 0.3) & (Z < 20)
cand = ok3 & (np.abs(X - z['xc']) < z['r'] * 1.25) & (np.abs(Z - z['zc']) < max(0.05, z['r'] * 1.3)) & (Y > z['ymin'] - 0.03) & (Y < z['ymax'] + 0.02)
cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 8)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); cand = (lab == k).astype(np.uint8)
col = np.clip(est['negro'] * 0.5 + est['blanco'] * 0.5, 0, 1)
col8 = (col[..., ::-1] * 255).astype(np.uint8).copy()
gm = np.full((H, W), cv2.GC_BGD, np.uint8)
gm[cv2.dilate(cand, np.ones((25, 25), np.uint8)) > 0] = cv2.GC_PR_BGD
gm[cand > 0] = cv2.GC_PR_FGD
gm[cv2.erode(cand, np.ones((9, 9), np.uint8)) > 0] = cv2.GC_FGD
bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
cv2.grabCut(col8, gm, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
jar = ((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(jar, 8)
k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); jar = (lab == k).astype(np.uint8)
jar = cv2.morphologyEx(jar, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
jar = cv2.morphologyEx(jar, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
cv2.imwrite(r'C:/td_puente/esc_camara.png', np.flipud(np.where(jar[..., None] > 0, col8, col8 // 4)))

# ajuste polinomico camara->proyector usando los pixeles validos SOBRE el jarron (un poco hacia adentro)
dentro = cv2.erode(jar, np.ones((5, 5), np.uint8)) > 0
ii, jj = np.nonzero(dentro & valido)
L.append('pixeles de jarron con codigo: %d de %d' % (len(ii), dentro.sum()))
u = (jj - 640.0) / 640.0; v = (ii - 360.0) / 360.0
def base(u, v, g=3):
	return np.stack([u ** a * v ** b for a in range(g + 1) for b in range(g + 1 - a)], -1)
A = base(u, v)
coef = []
for t, nom in ((px[ii, jj], 'x'), (py[ii, jj], 'y')):
	usar = np.ones(len(t), bool)
	for it in range(4):
		cf, *_ = np.linalg.lstsq(A[usar], t[usar], rcond=None)
		e = np.abs(A @ cf - t)
		usar = e < max(10.0, 2.5 * np.median(e[usar]))
	coef.append(cf)
	L.append('ajuste %s: error mediano %.1f px (cuantizacion %d px), usados %d' % (nom, np.median(e[usar]), 2 ** BMIN, usar.sum()))

# contorno del jarron en camara -> proyector
cs, _ = cv2.findContours(jar, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
ct = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float64)   # (x=j, y=i)
uc = (ct[:, 0] - 640.0) / 640.0; vc = (ct[:, 1] - 360.0) / 360.0
Ac = base(uc, vc)
poly = np.stack([Ac @ coef[0], Ac @ coef[1]], -1)
pm = np.zeros((H, W), np.uint8)
cv2.fillPoly(pm, [np.round(poly).astype(np.int32)], 1)
cs2, _ = cv2.findContours(pm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
ct2 = cv2.approxPolyDP(max(cs2, key=cv2.contourArea), 0.8, True)[:, 0, :].astype(np.float64)
R.store('sil_escaneo', ct2)
json.dump(ct2.tolist(), open(r'C:/td_puente/sil_escaneo.json', 'w'))
cv2.imwrite(r'C:/td_puente/esc_proyector.png', np.flipud(pm * 255))
L.append('silueta en proyector: %d puntos, x %d..%d, y %d..%d' % (len(ct2), ct2[:, 0].min(), ct2[:, 0].max(), ct2[:, 1].min(), ct2[:, 1].max()))
open(r'C:/td_puente/q_out.txt', 'w', encoding='utf-8').write('\n'.join(L))
