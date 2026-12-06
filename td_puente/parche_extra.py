def parchar(t):
	a = "	if raw_nivel - bl > 0.04:                                           # subio el agua: llego un vaso nuevo\n		S['quieto'] = 0.0\n"
	b = ("	S['grande_t'] = S.get('grande_t', 0.0) + dt if crec > 0.9 else 0.0       # cuanto lleva el arbol ya grande\n"
	     "	if raw_nivel - bl > 0.04:                                           # subio el agua: llego un vaso nuevo\n		S['quieto'] = 0.0\n"
	     "		if S['grande_t'] > 4.0:                                          # ya estaba grande y siguen echando: se daña\n			S['sobre'] = S.get('sobre', 0.0) + dt * 8.0\n")
	assert a in t, 'bloque de subida no encontrado'
	return t.replace(a, b, 1)
