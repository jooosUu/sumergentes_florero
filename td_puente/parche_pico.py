def parchar(s):
	a = "	S['area_est'] = n\n	return n > (0.01 if not S['puesto'] else 0.005) * m.size\n"
	b = ("	S['area_est'] = n\n"
	     "	if S['puesto']:\n"
	     "		S['n_pico'] = max(S.get('n_pico', 0), n)\n"
	     "		return n > 0.5 * S['n_pico']                       # sigue puesto mientras conserve la mitad del area medida con el\n"
	     "	S['n_pico'] = 0\n"
	     "	return n > 0.01 * m.size\n")
	assert a in s
	return s.replace(a, b)
