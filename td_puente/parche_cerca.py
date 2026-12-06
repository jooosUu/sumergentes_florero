def parchar(s):
	rep = [
		# cercania: se guarda la distancia de la persona mas cercana (metros)
		("	return [(p, 0.5 - v['x'] / (2 * ax), (v['y'] - y0) / (y1 - y0)) for p, v in sorted(d.items()) if abs(v.get('z', 0)) > 1e-3]",
		 "	vivos = [(p, v) for p, v in sorted(d.items()) if abs(v.get('z', 0)) > 1e-3]\n	S['dmin'] = min([v['z'] for p, v in vivos]) if vivos else 9.0\n	return [(p, 0.5 - v['x'] / (2 * ax), (v['y'] - y0) / (y1 - y0)) for p, v in vivos]"),
		("	S['heads'] = suave\n	n = len(suave)\n", "	S['heads'] = suave\n	n = len(suave)\n	if not quiere_k:\n		S['dmin'] = 2.6 - 1.6 * (1.0 if v[7] > 0.5 else 0.15) if n else 9.0     # simulado: tecla 8 = acercarse\n"),
		# el efecto sube con la cercania (de 2.6 m a 1.0 m)
		("	objetivo = min(1.0, base + 0.2 * S['en'] + 0.2 * S['prox']) if (n > 0 and S['puesto']) else 0.0",
		 "	cerca = max(0.0, min(1.0, (2.6 - S.get('dmin', 9.0)) / 1.6)) if n > 0 else 0.0\n	objetivo = min(1.0, base + 0.2 * S['en'] + 0.2 * S['prox'] + 0.55 * cerca ** 1.2) if (n > 0 and S['puesto']) else 0.0\n	if n < 3:\n		objetivo = min(objetivo, 0.9)                  # una o dos personas no lo rompen solas"),
		# explosion mas lenta: 14 cuadros por segundo en vez de 30 (~8.5 s en total)
		("		objpos = 120.0 + min(S['boom'] * 30.0, 119.0)", "		objpos = 120.0 + min(S['boom'] * 14.0, 119.0)"),
	]
	for a, b in rep:
		assert a in s, a[:70]
		s = s.replace(a, b, 1)
	return s
