def parchar(s):
	a = ("		S['n_pico'] = max(S.get('n_pico', 0), n)\n"
	     "		return int(chg.sum()) > 0.4 * S['n_pico']          # se retira en cuanto el area instantanea baja del 40 %\n")
	b = ("		pk = S.get('n_pico', 0) or n\n"
	     "		S['n_pico'] = pk * 0.99 + n * 0.01                  # nivel tipico con el florero puesto (promedio lento)\n"
	     "		S['n_inst'] = S.get('n_inst', n) * 0.8 + int(chg.sum()) * 0.2\n"
	     "		return S['n_inst'] > 0.4 * S['n_pico']              # se retira cuando el area (suavizada) baja del 40 %\n")
	assert a in s
	s = s.replace(a, b)
	a = "	pico = S.get('n_pico', 0)\n"
	assert a in s
	return s.replace(a, "	pico = S.get('n_pico', 0)\n	S['n_inst'] = None\n")
