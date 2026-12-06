def parchar(s):
	a = "		S['n_pico'] = pk * 0.99 + n * 0.01                  # nivel tipico con el florero puesto (promedio lento)\n"
	b = "		S['n_pico'] = (pk * 0.995 + n * 0.005) if n > 0.7 * pk else pk     # nivel tipico con el florero puesto; se congela si el area cae\n"
	assert a in s
	return s.replace(a, b)
