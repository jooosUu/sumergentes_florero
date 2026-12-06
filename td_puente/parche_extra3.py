def parchar(t):
	rep = [
		("	if raw_nivel - bl > 0.04:                                           # subio el agua: llego un vaso nuevo\n",
		 "	ev_prev = S.get('ev_now', False)\n	S['ev_now'] = raw_nivel - bl > 0.04\n	if raw_nivel - bl > 0.04:                                           # subio el agua: llego un vaso nuevo\n"),
		("			S['dano'] = S.get('dano', 0.0) + dt * 5.5\n",
		 "			if not ev_prev:\n				S['dano'] = S.get('dano', 0.0) + 5.0                  # cada vaso extra suma un golpe de daño\n			S['dano'] = S.get('dano', 0.0) + dt * 5.5\n"),
	]
	for a, b in rep:
		assert a in t, a[:60]
		t = t.replace(a, b, 1)
	return t
