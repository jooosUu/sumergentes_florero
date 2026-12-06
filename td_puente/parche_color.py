def parchar(s):
	rep = [
		("	d = np.abs(a - S['ref'])[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4).mean((1, 3))\n",
		 "	bs = max(1, h // 100)                                  # bloques: la camara a color (720p) ve el florero; la de profundidad no\n	d = np.abs(a - S['ref'])[:h // bs * bs, :w // bs * bs].reshape(h // bs, bs, w // bs, bs).mean((1, 3))\n"),
		("	return n > (40 if not S['puesto'] else 20)\n", "	return n > (0.01 if not S['puesto'] else 0.005) * m.size\n"),
	]
	for a, b in rep:
		assert a in s, a[:50]
		s = s.replace(a, b)
	return s

def parchar2(s):
	s = parchar(s)
	rep = [
		("	chg = d > c.par.Umbral.eval()\n", "	chg = d > max(0.1, c.par.Umbral.eval())\n"),
		("		if nd.par.active.eval() != quiere_k:\n", "		if nombre == 'kin_depth' and nd.par.image.eval() != 'color':\n			nd.par.image = 'color'\n		if nd.par.active.eval() != quiere_k:\n"),
	]
	for a, b in rep:
		assert a in s, a[:50]
		s = s.replace(a, b, 1)
	return s
