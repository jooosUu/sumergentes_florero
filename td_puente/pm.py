import ast
p='scripts/construir_manos.py'
s=open(p,encoding='utf-8').read()
NL = chr(92) + 'n'
rep=[
("     'manos': [], 'cx': 0.5, 'cy': 0.5}", "     'manos': [], 'cx': 0.5, 'cy': 0.5, 'cerr': 0.0, 'cerrada': {}}"),
("RE = re.compile(r'^p(" + chr(92) + "d+)/hand_(l|r):t([xyz])$')", "RE = re.compile(r'^p(" + chr(92) + "d+)/hand_(l|r):t([xyz])$')" + "\n" + "RG = re.compile(r'^p(" + chr(92) + "d+)/hand_(l|r)_closed$')"),
("def onFrameStart(frame):\n	c = op(R + '/controles')", "def grip_kinect():\n	# estado nativo del Kinect: mano cerrada (1) o no (0), solo con confianza alta\n	k = op(R + '/kinect')\n	cerr = {}\n	for ch in k.chans():\n		m = RG.match(ch.name)\n		if m:\n			p, l = int(m.group(1)), m.group(2)\n			conf = k.chan('p%d/hand_%s_confidence' % (p, l))\n			if conf is None or conf.eval() > 0.4:\n				cerr[(p, 0 if l == 'l' else 1)] = ch.eval()\n	return cerr\n\ndef onFrameStart(frame):\n	c = op(R + '/controles')"),
("	S['manos'] = suave\n", "	S['manos'] = suave\n	try:\n		g = grip_kinect() if quiere_k else {}\n	except Exception:\n		g = {}\n	for kk, vv in g.items():\n		S['cerrada'][kk] = S['cerrada'].get(kk, 0.0) + (vv - S['cerrada'].get(kk, 0.0)) * min(1.0, dt * 10)\n	cv = [S['cerrada'].get((m[0], m[1]), 0.0) for m in suave]\n	cerr = (sum(cv) / len(cv)) if cv else 0.0\n	S['cerr'] += (cerr - S['cerr']) * min(1.0, dt * 4)\n"),
("min(1.0, base + 0.15 * S['en'] + 0.2 * S['prox'])", "min(1.0, base + 0.15 * S['en'] + 0.2 * S['prox'] + 0.3 * S['cerr'])"),
("e.par.value8 = S['cy']\n", "e.par.value8 = S['cy']; e.par.value9 = S['cerr']\n"),
("['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania', 'cx', 'cy']", "['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania', 'cx', 'cy', 'punos']"),
("		a = 0.2 + 0.32 * ten\n		r = 0.012 + 0.012 * ten\n", "		a = 0.2 + 0.32 * ten\n		cer = L.S['cerrada'].get((p, lado), 0.0)\n		if cer > 0.5:\n			col = (1.0, 0.06, 0.05)                      # puno: rojo\n		a *= 1.0 + 0.5 * cer\n		r = 0.012 + 0.012 * ten + 0.008 * cer\n"),
("	                 'CERCANIA     %5.1f %%" + NL + "'", "	                 'CERCANIA     %5.1f %%" + NL + "'\n	                 'PUNOS        %5.1f %%" + NL + "'"),
("e['cercania'].eval() * 100, est)", "e['cercania'].eval() * 100, e['punos'].eval() * 100, est)"),
]
for a,b in rep:
    assert a in s, a[:70]; s=s.replace(a,b)
open(p,'w',encoding='utf-8').write(s); ast.parse(s); print('ok')
