def parchar(t):
	rep = [
		("	S['grande_t'] = S.get('grande_t', 0.0) + dt if crec > 0.9 else 0.0       # cuanto lleva el arbol ya grande\n",
		 "	if crec > 0.9:\n		S['grande_t'] = S.get('grande_t', 0.0) + dt            # cuanto lleva el arbol ya grande\n	elif crec < 0.7:\n		S['grande_t'] = 0.0\n	S['dano'] = max(0.0, S.get('dano', 0.0) - dt * 0.1)       # el daño por agua extra se recupera muy despacio\n"),
		("			S['sobre'] = S.get('sobre', 0.0) + dt * 8.0\n", "			S['dano'] = S.get('dano', 0.0) + dt * 3.0\n"),
		("	pud = max(0.0, min(1.0, (S['sobre'] - 3.0) / 10.0))\n",
		 "	pud = max(max(0.0, min(1.0, (S['sobre'] - 3.0) / 10.0)), min(1.0, S.get('dano', 0.0) / 10.0))\n"),
	]
	for a, b in rep:
		assert a in t, a[:60]
		t = t.replace(a, b, 1)
	return t
