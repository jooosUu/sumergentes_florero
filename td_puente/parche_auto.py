def parchar(s):
	i0 = s.index("def jarron_kinect(c):")
	i1 = s.index("def elegir_explosion():")
	nuevo = '''def jarron_kinect(c):
	# automatico: el florero es un cambio ESTABLE (varios segundos) respecto a la base vacia, en cualquier parte de la imagen.
	# quien pasa se mueve, no se queda -> no alcanza a acumularse y no cuenta.
	arr = op(R + '/kin_depth').numpyArray()
	if arr is None or S['ref'] is None:
		return S['puesto']
	a = arr[..., 0].astype(np.float32)
	if a.shape != S['ref'].shape:
		return S['puesto']
	h, w = a.shape
	d = np.abs(a - S['ref'])[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4).mean((1, 3))
	chg = d > c.par.Umbral.eval()
	m = S.get('acum')
	if m is None or m.shape != chg.shape:
		m = np.zeros(chg.shape, np.float32)
	m = m * 0.985 + chg.astype(np.float32) * 0.015
	S['acum'] = m
	n = int((m > 0.8).sum())
	S['area_est'] = n
	return n > (40 if not S['puesto'] else 20)

'''
	return s[:i0] + nuevo + s[i1:]
