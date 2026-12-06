def parchar(s):
	a = "	if jn and not S['j_prev']:\n		S['sim_puesto'] = not S['sim_puesto']\n"
	b = ("	if jn and not S['j_prev']:\n		if not S.get('manual'):\n			S['manual'] = True; S['sim_puesto'] = S['puesto']       # J activa el modo manual desde el estado actual\n"
	     "		S['sim_puesto'] = not S['sim_puesto']\n")
	assert a in s
	s = s.replace(a, b)
	a2 = "		pres = jarron_kinect(c) if quiere_k else S['sim_puesto']\n"
	b2 = "		pres = S['sim_puesto'] if (S.get('manual') or not quiere_k) else jarron_kinect(c)\n"
	assert a2 in s
	return s.replace(a2, b2)
