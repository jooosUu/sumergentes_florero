import re, ast, sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()

viejo = re.search(r"def blobs\(idx, t\):.*?\treturn out\n", s, re.S)
assert viejo
nuevo = r"""_num = {}
def blobs(idx, t):
	# blobs que aparecen y se van (como el blob tracking del video): cada uno vive ~1-2 s y vuelve a salir despues
	if not _num:
		for n, p in enumerate(sorted(datos()['puntos'], key=lambda q: (q['f'], q['id']))):
			_num[p['id']] = n + 1
	out = []
	for p in datos()['puntos']:
		i = p['id']
		if idx < p['f'] or _h(i, 1) > 0.32:
			continue
		periodo = 2.4 + 3.2 * _h(i, 7)
		dur = periodo * (0.2 + 0.22 * _h(i, 8))
		fase = (t + _h(i, 9) * periodo) % periodo
		if fase > dur:
			continue
		u = fase / dur
		k = max(0.0, min(1.0, u / 0.12, (1 - u) / 0.1))
		k = 1 - (1 - k) ** 3
		wpx = (22 + 64 * _h(i, 2) ** 1.6) * (0.75 if p['tipo'] == 'flor' else 1.0)
		hpx = wpx * (0.5 + 0.75 * _h(i, 3))
		jx = math.sin(t * 9 + i) * 1.5 + (_h(i, 4) - 0.5) * 22
		jy = math.cos(t * 7 + i * 1.7) * 1.5 + (_h(i, 5) - 0.5) * 22
		out.append(dict(id=i, x=p['x'] + jx / 1280.0, y=p['y'] + jy / 720.0, w=wpx * k / 1280.0, h=hpx * k / 720.0,
		                lleno=_h(i, 6) < 0.3, f=p['f'], n=_num[i], k=k))
	out.sort(key=lambda b: b['n'])
	return out
"""
s = s[:viejo.start()] + nuevo + s[viejo.end():]

rep = [
	# numeros solo cuando la caja esta casi completa
	("		if b['w'] * W < 14:\n			continue", "		if b['k'] < 0.6 or b['w'] * W < 14:\n			continue"),
	# lineas solo entre cajas visibles completas
	("			b = bl[j]\n			if math.hypot", "			b = bl[j]\n			if min(a['k'], b['k']) > 0.5 and math.hypot"),
	("vivos = len(T.blobs(idx, 0))", "vivos = len(T.blobs(idx, absTime.seconds))"),
	# sin fragmentos naranjas
	("setp(ren, 'geometry', 'geoGrietas geoFragmentos geoParticulas geoSemilla')", "setp(ren, 'geometry', 'geoGrietas geoParticulas geoSemilla')"),
]
for a, b in rep:
	assert a in s, a[:70]
	s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
for m in re.finditer(r"(\w+) = r'''(.*?)'''", s, re.S):
	ast.parse(m.group(2).replace('__R__', 'x').replace('__LISTA__', 's').replace('__CANAL__', 'c').replace('__W__', '1').replace('__H__', '1'))
print('ok')
