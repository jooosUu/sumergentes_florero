def parchar(s):
	a = "	d = np.abs(a - S['ref'])[:h // bs * bs, :w // bs * bs].reshape(h // bs, bs, w // bs, bs).mean((1, 3))\n"
	b = "	d = np.maximum(S['ref'] - a, 0)[:h // bs * bs, :w // bs * bs].reshape(h // bs, bs, w // bs, bs).mean((1, 3))     # solo 'mas oscuro que la base vacia' (inmune al auto-brillo de la camara)\n"
	assert a in s
	s = s.replace(a, b)
	a = "	chg = d > max(0.1, c.par.Umbral.eval())\n"
	assert a in s
	return s.replace(a, "	chg = d > 0.25\n")
