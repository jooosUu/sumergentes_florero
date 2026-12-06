def parchar(t):
	a = "	if raw_nivel > S.get('u_prev', 0.0) + 0.012:\n		S['quieto'] = 0.0\n	else:\n		S['quieto'] = S.get('quieto', 0.0) + dt\n	S['u_prev'] = max(raw_nivel, S.get('u_prev', 0.0) - 0.05 * dt)\n"
	b = ("	bl = S.get('base_lenta', raw_nivel)                               # nivel de los ultimos ~3 s\n"
	     "	bl += (raw_nivel - bl) * min(1.0, dt * 0.35)\n	S['base_lenta'] = bl\n"
	     "	if raw_nivel - bl > 0.04:                                           # subio el agua: llego un vaso nuevo\n		S['quieto'] = 0.0\n	else:\n		S['quieto'] = S.get('quieto', 0.0) + dt\n")
	assert a in t, 'no esta el bloque'
	t = t.replace(a, b)
	c1 = "	elif S['quieto'] == 0.0:\n		S['encoge'] = max(0.0, S.get('encoge', 0.0) - dt * 0.5)\n"
	c2 = "	elif S['quieto'] < 3.0:\n		S['encoge'] = max(0.0, S.get('encoge', 0.0) - dt * 1.2)\n"
	assert c1 in t, 'no esta el reinicio'
	return t.replace(c1, c2)
