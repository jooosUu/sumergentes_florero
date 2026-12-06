# Afina Mx/My/Mborde midiendo con la camara cuanta luz cae fuera del jarron (y cuanto jarron queda sin luz)
import numpy as np
R = op('/project1/florero_kinect'); K = R.op('kinect'); SAL = R.op('salida'); c = R.op('controles')
S = R.op('logica').module.S
pat = R.op('patron')
LOG = []
est = {}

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
		if st['n'] > intentos: LOG.append('FALLO %s' % img); sig(None); return
		run("args[0]()", g, delayFrames=4)
	run("args[0]()", g, delayFrames=8)

def frescos(n, sig):
	st = {'acc': [], 'prev': None, 't': 0}
	def g():
		st['t'] += 1
		a = K.numpyArray()[..., :3].astype(np.float32).sum(2) / 3
		if a.shape[0] == 720 and (st['prev'] is None or np.abs(a - st['prev']).max() > 0):
			if st['prev'] is not None: st['acc'].append(a)
			st['prev'] = a
		if len(st['acc']) >= n or st['t'] > 200:
			sig(np.mean(st['acc'], 0)); return
		run("args[0]()", g, delayFrames=2)
	g()

PRUEBAS = []
for b in (0, -3):
	for my in (-16, -8, 0, 8, 16):
		for mx in (-16, -8, 0, 8, 16):
			PRUEBAS.append((mx, my, b))

def inicio():
	est['x0'] = (c.par.Mx.eval(), c.par.My.eval(), c.par.Mborde.eval())
	esperar_imagen('colorpointcloud', 720, con_cpc)

def con_cpc(cpc):
	est['Z'] = cpc[..., 2]
	R.store('cal_dot', None); pat.cook(force=True)
	SAL.inputConnectors[0].connect(pat)           # negro
	esperar_imagen('color', 720, lambda a: run("args[0]()", lambda: frescos(3, con_negro), delayFrames=25))

def con_negro(O):
	est['O'] = O
	SAL.inputConnectors[0].connect(R.op('mascara_jarron'))
	est['k'] = 0; est['res'] = []
	probar()

def probar():
	mx, my, b = PRUEBAS[est['k']]
	c.par.Mx = est['x0'][0] + mx; c.par.My = est['x0'][1] + my; c.par.Mborde = b
	run("args[0]()", lambda: frescos(2, medir), delayFrames=20)

def medir(L):
	Z = est['Z']; lit = (L - est['O']) > 0.12
	if 'banda' not in est:
		# primera medicion: define la zona y la profundidad del jarron
		ii, jj = np.nonzero(lit)
		zl = Z[lit]; zl = zl[(zl > 0.3) & (zl < 20)]
		est['Zv'] = float(np.percentile(zl, 20))
		i0, i1, j0, j1 = ii.min() - 40, ii.max() + 40, jj.min() - 40, jj.max() + 40
		est['caja'] = (max(0, i0), i1, max(0, j0), j1)
	i0, i1, j0, j1 = est['caja']
	Zc = Z[i0:i1, j0:j1]; lc = lit[i0:i1, j0:j1]
	jarron = np.abs(Zc - est['Zv']) < 0.07
	est['banda'] = True
	fuera = int((lc & ~jarron).sum())             # luz que cae en el respaldo / fondo
	falta = int((jarron & ~lc).sum())             # jarron sin luz
	est['res'].append((fuera + falta, fuera, falta) + PRUEBAS[est['k']])
	est['k'] += 1
	if est['k'] < len(PRUEBAS): probar()
	else: fin()

def fin():
	res = sorted(est['res'])
	tot, fu, fa, mx, my, b = res[0]
	c.par.Mx = est['x0'][0] + mx; c.par.My = est['x0'][1] + my; c.par.Mborde = b
	base = [r for r in est['res'] if r[3:] == (0, 0, 0)][0]
	LOG.append('sin ajuste: fuera=%d falta=%d' % (base[1], base[2]))
	LOG.append('mejor: Mx=%+d My=%+d borde=%d -> fuera=%d falta=%d' % (mx, my, b, fu, fa))
	LOG.append('top5: ' + str(res[:5]))
	K.par.image = 'depth'
	SAL.inputConnectors[0].connect(R.op('con_hud'))
	open(r'C:/td_puente/q_out.txt', 'w').write('\n'.join(LOG))

inicio()
