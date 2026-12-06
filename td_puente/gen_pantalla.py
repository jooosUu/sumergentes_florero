import re, ast
BASE = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/'
src = open(BASE + 'scripts/construir_ojos.py', encoding='utf-8').read()
Q = "'''"

SHADER = "SHADER = r" + Q + r"""
uniform vec4 uState;   // x=tension y=boom(seg, <0 = no) z=reparando w=personas
uniform vec4 uMisc;    // x=tiempo y=aspecto z=agitacion w=guia (1 = esperando el florero real)
out vec4 fragColor;

float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 hash2(vec2 p){ return vec2(hash(p), hash(p + 19.19)); }
float vn(vec2 p){
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
vec4 vor(vec2 p){
	vec2 n = floor(p), f = fract(p);
	float d1 = 8.0, d2 = 8.0; vec2 id = vec2(0);
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){
		vec2 g = vec2(i, j); vec2 o = hash2(n + g); o = 0.5 + 0.42 * sin(6.2831 * o);
		vec2 r = g + o - f; float d = dot(r, r);
		if (d < d1){ d2 = d1; d1 = d; id = n + g; } else if (d < d2){ d2 = d; }
	}
	return vec4(sqrt(d1), sqrt(d2) - sqrt(d1), id);
}
float perfil(float y){
	float w = y < 0.36 ? 0.145 : 0.0;
	float t = clamp((y - 0.36) / 0.16, 0.0, 1.0);
	if (y >= 0.36 && y < 0.52) w = 0.145 + (0.265 - 0.145) * (t * t * (3.0 - 2.0 * t));
	if (y >= 0.52) w = 0.265 - 0.02 * clamp((y - 0.52) / 0.48, 0.0, 1.0);
	float base = clamp((y - 0.94) / 0.06, 0.0, 1.0);
	return w * (1.0 - 0.18 * base * base);
}
float vaso(vec2 p, float asp){
	float esc = 0.86;
	vec2 r = p - vec2(0.5 * asp, 0.5);
	float yy = 0.5 - r.y / esc;
	if (yy < 0.0 || yy > 1.0) return 0.0;
	float d = perfil(yy) * esc - abs(r.x);
	return clamp(d * 720.0 / 1.6 + 0.5, 0.0, 1.0);
}

void main(){
	vec2 uv = vUV.st;
	float t = uMisc.x, asp = uMisc.y, agit = uMisc.z, guia = uMisc.w;
	float ten = uState.x, boom = uState.y, rep = uState.z, n = uState.w;
	vec2 p = vec2(uv.x * asp, uv.y);
	float miedo = smoothstep(0.05, 0.25, ten);
	float ira = smoothstep(0.3, 0.55, ten);
	float odio = smoothstep(0.6, 0.85, ten);

	vec2 tr = vec2(sin(t * 63.0 + p.y * 40.0), cos(t * 71.0 + p.x * 35.0)) * (0.0016 * miedo + 0.0035 * odio);
	vec2 sp = p + tr;
	float m = vaso(sp, asp);

	vec3 barro = mix(vec3(0.55, 0.27, 0.15), vec3(0.72, 0.4, 0.24), vn(sp * 9.0));
	barro *= 0.75 + 0.5 * vn(sp * 55.0);
	float luz = 0.55 + 0.6 * clamp(((sp.x / asp) - 0.5) * -1.4 + 0.5, 0.0, 1.0);
	vec3 body = barro * luz;
	float rim = clamp(m - 0.25 * (vaso(sp + vec2(0.004, 0.0), asp) + vaso(sp - vec2(0.004, 0.0), asp) + vaso(sp + vec2(0.0, 0.004), asp) + vaso(sp - vec2(0.0, 0.004), asp)), 0.0, 1.0) * 6.0;
	body += vec3(1.0, 0.85, 0.75) * rim * 0.25;
	body = mix(body, body * vec3(1.15, 0.6, 0.55), ira * 0.7);

	vec4 v = vor(p * 7.5 + 3.0);
	float te = max(ten, rep * 0.8);
	float reveal = vn(p * 5.0 + 11.0);
	float gate = smoothstep(0.0, 0.12, te * 1.35 - (1.0 - reveal)) * smoothstep(0.2, 0.36, te);
	float ancho = mix(0.012, 0.11, odio) + 0.015 * ira;
	float linea = (1.0 - smoothstep(0.0, ancho, v.y)) * gate;
	float nucleo = (1.0 - smoothstep(0.0, ancho * 0.45, v.y)) * gate;
	vec3 cGr = mix(vec3(0.08, 0.0, 0.0), vec3(1.0, 0.1, 0.06), ira);
	cGr = mix(cGr, vec3(1.0, 0.92, 0.85), odio * 0.7);
	cGr = mix(cGr, vec3(1.0, 0.76, 0.3), rep);
	body = mix(body, vec3(0.02), nucleo * odio * 0.85);
	body += cGr * linea * (0.8 + odio);

	float halo = 0.0;
	for (int k = 0; k < 8; k++){
		float a = 6.2831 * float(k) / 8.0;
		halo += vaso(sp + vec2(cos(a), sin(a)) * 0.05, asp) + vaso(sp + vec2(cos(a), sin(a)) * 0.11, asp);
	}
	halo = halo / 16.0 * (1.0 - m);
	vec3 cAura = mix(vec3(0.75, 0.8, 0.95), vec3(1.0, 0.1, 0.08), ira);
	cAura = mix(cAura, vec3(1.0, 0.75, 0.35), rep);
	vec3 col = cAura * halo * (0.15 + 0.7 * ten);
	col = mix(col, body, m);

	if (boom >= 0.0){
		vec4 vc = vor(p * 7.5 + 3.0);
		vec2 hh = hash2(vc.zw);
		vec2 dir = (hh - 0.5) * vec2(2.2, 1.4);
		vec2 disp = dir * boom * 0.55 + vec2(0.0, -1.0) * boom * boom * 0.45 * (0.4 + hh.x);
		float ms = vaso(p - disp, asp);
		float vida = 1.0 - smoothstep(2.5, 6.0, boom);
		vec3 trozo = barro * (0.55 + 0.45 * sin(hash(vc.zw) * 6.28 * boom + 1.0));
		float borde = 1.0 - smoothstep(0.0, 0.05, vc.y);
		col = (trozo + vec3(1.0, 0.3, 0.2) * borde * 0.6) * ms * vida;
		col += vec3(1.0, 0.35, 0.3) * exp(-boom * 6.0) * 1.2 * (m + 0.3 * halo);
	}

	vec2 gp = vec2(p.x * 26.0, p.y * 14.0 - t * (0.6 + 1.4 * ten));
	vec2 gi = floor(gp); vec2 gf = fract(gp) - 0.5;
	float on = step(1.0 - (0.03 + 0.2 * ten), hash(gi + 4.0));
	float ch = on * (1.0 - smoothstep(0.0, 0.07, length(gf - (hash2(gi) - 0.5) * 0.6)));
	col += mix(vec3(1.0), vec3(1.0, 0.1, 0.1), step(0.55, hash(gi + 9.0))) * ch * (0.15 + 0.8 * ten);

	if (guia > 0.5 && (boom < 0.0 || boom > 6.0)){
		float aro = 1.0 - smoothstep(0.0, 0.5, clamp(abs(vaso(p, asp) - 0.5) * 2.0, 0.0, 1.0));
		float dash = step(0.5, fract(p.y * 40.0 + p.x * 25.0 - t * 1.5));
		col += vec3(1.0) * aro * (0.35 + 0.65 * dash) * (0.5 + 0.5 * sin(t * 3.0) * sin(t * 3.0));
	}

	col += vec3(0.07, 0.004, 0.006) * (1.0 - uv.y) * (1.0 - m);
	fragColor = TDOutputSwizzle(vec4(max(col, 0.0), 1.0));
}
""" + Q + "\n"
m = re.search(r"SHADER = r'''.*?'''\n", src, re.S)
s = src[:m.start()] + SHADER + src[m.end():]

LOGICA = "COD_LOGICA = r" + Q + r"""import math, re
import numpy as np
R = '__R__'
A = __W__ / __H__
S = {'ten': 0.0, 'n': 0.0, 'en': 0.0, 'prox': 0.0, 'boom': -1.0, 'rep': 0.0, 'nsim': 1, 'keys': [0] * 9, 'heads': [],
     'pre_t': 0.0, 'puesto': True, 'ref': None, 'sim_puesto': True, 'j_prev': False}
RH = re.compile(r'^p(\d+)/head:t([xyz])$')

def heads_sim(t, nsim, agit, acerca):
	out = []
	for i in range(nsim):
		cx = 0.5 + (i - (nsim - 1) / 2.0) * (0.2 if nsim > 1 else 0)
		cx = cx + (0.5 - cx) * 0.8 * acerca
		out.append((i, cx + (0.05 + 0.18 * agit) * math.sin(t * (0.5 + 2.2 * agit) + i * 1.9), 0.62 + (0.04 + 0.12 * agit) * math.sin(t * (0.8 + 2.5 * agit) + i * 2.4)))
	return out

def heads_kinect(c):
	k = op(R + '/kinect')
	d = {}
	for ch in k.chans():
		m = RH.match(ch.name)
		if m:
			d.setdefault(int(m.group(1)), {})[m.group(2)] = ch.eval()
	ax, y0, y1 = c.par.Alcancex.eval(), c.par.Ymin.eval(), c.par.Ymax.eval()
	return [(p, 0.5 - v['x'] / (2 * ax), (v['y'] - y0) / (y1 - y0)) for p, v in sorted(d.items()) if abs(v.get('z', 0)) > 1e-3]

def jarron_kinect(c):
	# el florero real esta puesto si la profundidad en la zona (Roi) difiere de la base vacia calibrada
	arr = op(R + '/kin_depth').numpyArray()
	if arr is None:
		return S['puesto']
	a = arr[..., 0].astype(np.float32)
	if S['ref'] is None:
		S['ref'] = a.copy()
	h, w = a.shape
	x0, y0, rw, rh = c.par.Roix.eval(), c.par.Roiy.eval(), c.par.Roiw.eval(), c.par.Roih.eval()
	i0, i1 = max(0, int((y0 - rh / 2) * h)), min(h, int((y0 + rh / 2) * h))
	j0, j1 = max(0, int((x0 - rw / 2) * w)), min(w, int((x0 + rw / 2) * w))
	if i1 <= i0 or j1 <= j0:
		return S['puesto']
	return float((np.abs(a - S['ref'])[i0:i1, j0:j1] > c.par.Umbral.eval()).mean()) > 0.3

def onFrameStart(frame):
	c = op(R + '/controles')
	e = op(R + '/estado')
	dt = min(0.1, max(0.001, absTime.stepSeconds))
	t = absTime.seconds
	quiere_k = c.par.Fuente.eval() == 'kinect'
	for nombre in ('kinect', 'kin_depth'):
		nd = op(R + '/' + nombre)
		if nd.par.active.eval() != quiere_k:
			nd.par.active = quiere_k
	if c.par.Calibrar.eval():
		c.par.Calibrar = False
		try:
			S['ref'] = op(R + '/kin_depth').numpyArray()[..., 0].astype(np.float32)
		except Exception:
			pass
	k = op(R + '/teclado')
	v = [k[i].eval() if i < k.numChans else 0 for i in range(9)]
	for nm, i in (('1', 0), ('2', 1), ('3', 2), ('4', 3), ('5', 4), ('6', 5)):
		if v[i] > 0.5 and not S['keys'][i]:
			S['nsim'] = int(nm)
	if v[8] > 0.5 and not S['keys'][8]:
		S['nsim'] = 0
	S['keys'] = [1 if x > 0.5 else 0 for x in v]
	kj = op(R + '/teclado_j')
	jn = kj[0].eval() > 0.5 if kj.numChans else False
	if jn and not S['j_prev']:
		S['sim_puesto'] = not S['sim_puesto']
	S['j_prev'] = jn
	try:
		pres = jarron_kinect(c) if quiere_k else S['sim_puesto']
		hs = heads_kinect(c) if quiere_k else heads_sim(t, S['nsim'], 1.0 if v[6] > 0.5 else 0.1, 1.0 if v[7] > 0.5 else 0.0)
	except Exception:
		pres, hs = S['puesto'], []
	if pres == S['puesto']:
		S['pre_t'] = 0.0
	else:
		S['pre_t'] += dt
		if S['pre_t'] > 0.8:
			S['puesto'] = pres
			S['pre_t'] = 0.0
			if not pres:
				S['boom'] = 0.0; S['rep'] = 0.0
			else:
				S['boom'] = -1.0; S['rep'] = 1.0
	prev = {h[0]: h for h in S['heads']}
	suave, vel = [], 0.0
	for p, x, y in hs:
		if p in prev:
			_, px, py = prev[p]
			nx, ny = px + (x - px) * min(1.0, dt * 10), py + (y - py) * min(1.0, dt * 10)
			vel += math.hypot((nx - px) * A, ny - py) / dt
		else:
			nx, ny = x, y
		suave.append((p, nx, ny))
	S['heads'] = suave
	n = len(suave)
	S['n'] += (n - S['n']) * min(1.0, dt * 3)
	S['en'] += (min(1.0, (vel / max(1, n)) / 0.8) - S['en']) * min(1.0, dt * 4)
	prox = 0.0
	if n > 1:
		cx = sum(h[1] for h in suave) / n; cy = sum(h[2] for h in suave) / n
		prox = max(0.0, 1.0 - (sum(math.hypot((h[1] - cx) * A, h[2] - cy) for h in suave) / n) / 0.4)
	S['prox'] += (prox - S['prox']) * min(1.0, dt * 3)
	base = (0.0, 0.15, 0.4, 0.6, 0.78, 0.9, 0.95)[min(6, n)]
	objetivo = min(1.0, base + 0.2 * S['en'] + 0.2 * S['prox']) if (n > 0 and S['puesto']) else 0.0
	if objetivo > S['ten']:
		S['ten'] = min(objetivo, S['ten'] + c.par.Subida.eval() * dt)
	else:
		S['ten'] = max(objetivo, S['ten'] - c.par.Bajada.eval() * dt)
	if S['boom'] < 0 and S['ten'] >= 0.97 and n >= 4 and S['puesto']:
		S['boom'] = 0.0
	if S['boom'] >= 0:
		S['boom'] += dt
		if S['puesto'] and S['ten'] < 0.55 and S['boom'] > 4.0:
			S['boom'] = -1.0; S['rep'] = 1.0
	if S['rep'] > 0:
		S['rep'] = max(0.0, S['rep'] - dt * (0.12 if S['ten'] < 0.3 else 0.03)) if S['ten'] < 0.6 else 0.0
	etapa = 0
	if n > 0 and S['puesto']:
		tt = S['ten']
		etapa = 1 if tt > 0.05 else 0
		etapa = 2 if tt > 0.3 else etapa
		etapa = 3 if tt > 0.6 else etapa
	if S['boom'] >= 0:
		etapa = 4
	e.par.value0 = S['ten']; e.par.value1 = S['boom']; e.par.value2 = S['rep']; e.par.value3 = float(etapa)
	e.par.value4 = S['n']; e.par.value5 = S['en']; e.par.value6 = 0.0 if S['puesto'] else 1.0
	return
""" + Q + "\n"
m = re.search(r"COD_LOGICA = r'''.*?'''\n", s, re.S)
s = s[:m.start()] + LOGICA + s[m.end():]

# --- el glsl: sin array de cabezas, sin cara, sin foto
s = re.sub(r"\tsetp\(gl, 'vec2name', 'uCara'\).*?setp\(gl, 'array0name'.*?\n", "", s, flags=re.S)
s = s.replace("	setexpr(gl, 'vec1valuez', \"%s['energia']\" % E)", "	setexpr(gl, 'vec1valuez', \"%s['energia']\" % E); setexpr(gl, 'vec1valuew', \"%s['cercania']\" % E)")
s = re.sub(r"\tfoto = nodo\(moviefileinTOP.*?\n\tsetp\(foto.*?\n", "", s)
s = s.replace("	gl.inputConnectors[0].connect(foto)\n", "")
# --- nodos: teclado J, kinect depth, parametros de la zona del florero
s = s.replace("	setp(tec, 'keys', '1 2 3 4 5 6 7 8 0')", "	setp(tec, 'keys', '1 2 3 4 5 6 7 8 0')\n	tj = nodo(keyboardinCHOP, 'teclado_j', 1, 1)\n	setp(tj, 'keys', 'j')\n	kd = nodo(kinectTOP, 'kin_depth', 0, 1)           # nace apagado: sin sensor puede tumbar TD\n	setp(kd, 'active', False)\n	setmenu(kd, 'image', 'depth')")
s = s.replace("	pg.appendToggle('Hud', label='Mostrar panel de datos')[0].val = True",
 "	pg.appendToggle('Hud', label='Mostrar panel de datos')[0].val = True\n	pg.appendPulse('Calibrar', label='Calibrar base vacia (sin el florero)')\n	for n, lab, val, lo, hi in [('Umbral', 'Umbral de cambio de profundidad', 0.02, 0.002, 0.2), ('Roix', 'Zona del florero real: centro X', 0.5, 0, 1), ('Roiy', 'Zona del florero real: centro Y', 0.55, 0, 1), ('Roiw', 'Zona del florero real: ancho', 0.2, 0.02, 1), ('Roih', 'Zona del florero real: alto', 0.35, 0.02, 1)]:\n		q = pg.appendFloat(n, label=lab)[0]; q.val = val; q.normMin = lo; q.normMax = hi")
s = s.replace("['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania']", "['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania']")
# objetivos (array) ya no se usa
s = re.sub(r"\tob = nodo\(scriptCHOP, 'objetivos', 3, 2\)\n\tdob = dat\('objetivos_cod', COD_OBJETIVOS, 2, 2\)\n\tsetp\(ob, 'callbacks', dob.name\)\n", "", s)
# cara: ya no
s = re.sub(r"\tcara = nodo\(constantCHOP, 'cara', 0, 4\).*?setmenu\(udp, 'format', 'message'\)\n\n", "", s, flags=re.S)
# nombres y logs
s = s.replace("NOMBRE = 'florero_ojos'", "NOMBRE = 'florero_pantalla'")
s = s.replace("C:/td_puente/log_ojos.txt", "C:/td_puente/log_pantalla.txt")
s = s.replace("'FLOREROOJOS", "'FLORERO PANTALLA")
s = s.replace("FLORERO OJOS listo", "FLORERO PANTALLA listo")
# HUD
s = s.replace("est = 'DORMIDOS' if n == 0 else ('REPARACION' if e['rep'].eval() > 0.05 else NOM[int(e['etapa'].eval())])",
              "est = 'SIN FLORERO' if e['cercania'].eval() > 0.5 else ('REPARACION' if e['rep'].eval() > 0.05 else NOM[int(e['etapa'].eval())])")
s = s.replace("NOM = ['DORMIDOS', 'MIEDO', 'IRA', 'ODIO', 'SUFRIMIENTO']", "NOM = ['REPOSO', 'MIEDO', 'IRA', 'ODIO', 'SUFRIMIENTO']")
open(BASE + 'scripts/construir_pantalla.py', 'w', encoding='utf-8').write(s)
ast.parse(s)
for mm in re.finditer(r"(\w+) = r'''(.*?)'''", s, re.S):
	if mm.group(1) != 'SHADER':
		ast.parse(mm.group(2).replace('__R__', 'x').replace('__W__', '1').replace('__H__', '1'))
print('generado', len(s))
