def parchar(s):
	a = "		pres = S['sim_puesto'] if (S.get('manual') or not quiere_k) else jarron_kinect(c)\n"
	b = "		pres = jarron_kinect(c) if quiere_k else S['sim_puesto']      # con Kinect: siempre automatico (J solo en modo simulado)\n"
	assert a in s
	return s.replace(a, b)
