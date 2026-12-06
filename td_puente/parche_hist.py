def parchar(s):
	a = ("	if S['puesto']:\n"
	     "		S['n_pico'] = max(S.get('n_pico', 0), n)\n"
	     "		return n > 0.5 * S['n_pico']                       # sigue puesto mientras conserve la mitad del area medida con el\n"
	     "	S['n_pico'] = 0\n"
	     "	return n > 0.01 * m.size\n")
	b = ("	if S['puesto']:\n"
	     "		S['n_pico'] = max(S.get('n_pico', 0), n)\n"
	     "		return n > 0.4 * S['n_pico']                       # se retira cuando pierde mas de la mitad del area medida\n"
	     "	pico = S.get('n_pico', 0)\n"
	     "	return n > (0.7 * pico if pico > 0 else 0.01 * m.size)   # vuelve solo si recupera casi toda el area (evita parpadeo)\n")
	assert a in s
	return s.replace(a, b)
