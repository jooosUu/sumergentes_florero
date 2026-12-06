def parchar(s):
	rep = [
		("	m = m * 0.985 + chg.astype(np.float32) * 0.015\n", "	m = m * 0.95 + chg.astype(np.float32) * 0.05\n"),
		("		return n > 0.4 * S['n_pico']                       # se retira cuando pierde mas de la mitad del area medida\n",
		 "		return int(chg.sum()) > 0.4 * S['n_pico']          # se retira en cuanto el area instantanea baja del 40 %\n"),
		("		if S['pre_t'] > 0.8:\n", "		if S['pre_t'] > 0.35:\n"),
	]
	for a, b in rep:
		assert a in s, a[:50]
		s = s.replace(a, b)
	return s
