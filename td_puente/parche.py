import sys
def parchar(s):
	a = "	if u > 0.008:\n		obj_crec = min(1.0, 0.08 + 0.92 * math.pow(u, exp_c))\n	else:\n		obj_crec = 0.0\n"
	b = ("	if u > 0.008:\n		obj_crec = min(1.0, 0.08 + 0.92 * math.pow(u, exp_c))\n	else:\n		obj_crec = 0.0\n"
	     "	# con el tiempo sin agua nueva, el arbol se va encogiendo (empieza al minuto)\n"
	     "	if u > S.get('u_prev', 0.0) + 0.004:\n		S['quieto'] = 0.0\n	else:\n		S['quieto'] = S.get('quieto', 0.0) + dt\n"
	     "	S['u_prev'] = max(u, S.get('u_prev', 0.0) - 0.05 * dt)\n"
	     "	if S['quieto'] > c.par.Encoger.eval():\n		S['encoge'] = min(1.0, S.get('encoge', 0.0) + dt / max(5.0, c.par.Encogerdur.eval()))\n"
	     "	elif S['quieto'] == 0.0:\n		S['encoge'] = max(0.0, S.get('encoge', 0.0) - dt * 0.5)\n"
	     "	if S['fase'] == 'crece':\n		obj_crec *= (1.0 - 0.9 * S.get('encoge', 0.0))\n")
	assert a in s
	return s.replace(a, b)
if len(sys.argv) > 1:
	p = sys.argv[1]; s = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(parchar(s)); print('script ok')
def parchar2(s):
	a = "	if S['fase'] == 'crece':\n		obj_crec *= (1.0 - 0.9 * S.get('encoge', 0.0))\n"
	b = a.replace("	if S['fase'] == 'crece':", "	if S['fase'] == 'roto' and S.get('encoge', 0.0) > 0.05:\n		S['fase'] = 'crece'                              # sin agua nueva, deja de estar florecido y se encoge\n	if S['fase'] == 'crece':")
	assert a in s
	return s.replace(a, b)
if len(sys.argv) > 2:
	p = sys.argv[2]; s = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(parchar2(s)); print('script2 ok')
