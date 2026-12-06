def parchar(t):
	rep = [
		("	seco = e.par.value5.eval()\n",
		 "	seco = e.par.value5.eval()\n"
		 "	# exceso de agua: si el nivel se mantiene muy por encima de 'lleno', el arbol se ahoga y se pudre\n"
		 "	if raw_nivel > c.par.Ahogo.eval():\n		S['sobre'] = S.get('sobre', 0.0) + dt\n	else:\n		S['sobre'] = max(0.0, S.get('sobre', 0.0) - dt * 2.0)\n"
		 "	pud = max(0.0, min(1.0, (S['sobre'] - 3.0) / 10.0))\n"),
		("	if S['fase'] == 'crece':\n		obj_crec *= (1.0 - 0.9 * S.get('encoge', 0.0))\n",
		 "	if S['fase'] == 'roto' and pud > 0.3:\n		S['fase'] = 'crece'                              # ahogado: ya no florece\n"
		 "	if S['fase'] == 'crece':\n		obj_crec *= (1.0 - 0.9 * S.get('encoge', 0.0))\n		obj_crec *= (1.0 - 0.55 * pud)\n"),
		("	e.par.value5 = seco\n", "	if S['fase'] != 'muere':\n		seco = pud                                        # podrido: tallos y hojas se ponen cafes\n	e.par.value5 = seco\n"),
	]
	for a, b in rep:
		assert a in t, a[:50]
		t = t.replace(a, b, 1)
	return t
