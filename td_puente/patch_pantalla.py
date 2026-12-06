import re, ast
BASE = 'G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/'
p = BASE + 'scripts/construir_pantalla.py'
s = open(p, encoding='utf-8').read()
Q = "'''"

# 1) shader: solo fondo (brasas, brillo rojo, aura y guia). El florero ahora es el video 3D de Blender.
BG = "SHADER = r" + Q + r"""
uniform vec4 uState;   // x=tension y=boom z=reparando w=personas
uniform vec4 uMisc;    // x=tiempo y=aspecto z=agitacion w=guia
out vec4 fragColor;

float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
vec2 hash2(vec2 p){ return vec2(hash(p), hash(p + 19.19)); }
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
	return clamp((perfil(yy) * esc - abs(r.x)) * 720.0 / 1.6 + 0.5, 0.0, 1.0);
}
void main(){
	vec2 uv = vUV.st;
	float t = uMisc.x, asp = uMisc.y, guia = uMisc.w;
	float ten = uState.x, boom = uState.y, rep = uState.z;
	vec2 p = vec2(uv.x * asp, uv.y);
	float ira = smoothstep(0.3, 0.55, ten);
	float m = vaso(p, asp);
	vec3 col = vec3(0.0);
	// aura detras del florero
	float halo = 0.0;
	for (int k = 0; k < 8; k++){
		float a = 6.2831 * float(k) / 8.0;
		halo += vaso(p + vec2(cos(a), sin(a)) * 0.06, asp) + vaso(p + vec2(cos(a), sin(a)) * 0.14, asp);
	}
	halo /= 16.0;
	vec3 cAura = mix(vec3(0.75, 0.8, 0.95), vec3(1.0, 0.1, 0.08), ira);
	cAura = mix(cAura, vec3(1.0, 0.75, 0.35), rep);
	col += cAura * halo * (0.12 + 0.6 * ten) * (boom < 0.0 || boom < 3.0 ? 1.0 : 0.3);
	if (boom >= 0.0 && boom < 0.6) col += vec3(1.0, 0.3, 0.2) * exp(-boom * 5.0) * 0.8 * (halo + m);
	// brasas rojas y blancas
	vec2 gp = vec2(p.x * 26.0, p.y * 14.0 - t * (0.6 + 1.4 * ten));
	vec2 gi = floor(gp); vec2 gf = fract(gp) - 0.5;
	float on = step(1.0 - (0.03 + 0.2 * ten), hash(gi + 4.0));
	float ch = on * (1.0 - smoothstep(0.0, 0.07, length(gf - (hash2(gi) - 0.5) * 0.6)));
	col += mix(vec3(1.0), vec3(1.0, 0.1, 0.1), step(0.55, hash(gi + 9.0))) * ch * (0.15 + 0.8 * ten);
	// contorno guia mientras falta el florero real
	if (guia > 0.5 && (boom < 0.0 || boom > 4.5)){
		float aro = 1.0 - smoothstep(0.0, 0.5, clamp(abs(m - 0.5) * 2.0, 0.0, 1.0));
		float dash = step(0.5, fract(p.y * 40.0 + p.x * 25.0 - t * 1.5));
		col += vec3(1.0) * aro * (0.35 + 0.65 * dash) * (0.5 + 0.5 * sin(t * 3.0) * sin(t * 3.0));
	}
	col += vec3(0.07, 0.004, 0.006) * (1.0 - uv.y);
	fragColor = TDOutputSwizzle(vec4(max(col, 0.0), 1.0));
}
""" + Q + "\n"
m = re.search(r"SHADER = r'''.*?'''\n", s, re.S)
s = s[:m.start()] + BG + s[m.end():]

# 2) logica: posicion en la secuencia 3D (0-119 fisuras, 120-239 estallido)
a = "	e.par.value0 = S['ten']; e.par.value1 = S['boom']; e.par.value2 = S['rep']; e.par.value3 = float(etapa)\n"
b = ("	# posicion en el video del florero 3D: fisuras segun la tension; estalla en tiempo real; se repara hacia atras\n"
     "	if S['boom'] >= 0:\n		objpos = 120.0 + min(S['boom'] * 30.0, 119.0)\n	else:\n		objpos = min(119.0, S['ten'] * 119.0)\n"
     "	if S['boom'] >= 0 or objpos > S.get('pos', 0.0):\n		S['pos'] = objpos if S['boom'] >= 0 else min(objpos, S.get('pos', 0.0) + 90.0 * dt)\n"
     "	else:\n		S['pos'] = max(objpos, S.get('pos', 0.0) - 60.0 * dt)\n"
     + a)
assert a in s
s = s.replace(a, b, 1)
a = "e.par.value6 = 0.0 if S['puesto'] else 1.0\n"
assert a in s
s = s.replace(a, "e.par.value6 = 0.0 if S['puesto'] else 1.0; e.par.value7 = S['pos']\n", 1)
s = s.replace("['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania']", "['tension', 'boom', 'rep', 'etapa', 'personas', 'energia', 'cercania', 'pos']")

# 3) nodos: video 3D + tinte, encima del fondo
a = "	fin = nodo(overTOP, 'con_hud', 7, 4)\n	fin.inputConnectors[0].connect(ht); fin.inputConnectors[1].connect(gl)\n"
assert a in s
b = ("	vid = nodo(moviefileinTOP, 'florero3d', 5, 2)\n"
     "	setexpr(vid, 'file', \"parent().par.Carpeta.eval() + '/render/florero.mov'\")\n"
     "	setmenu(vid, 'playmode', 'specify'); setmenu(vid, 'indexunit', 'frame'); setp(vid, 'interp', True)\n"
     "	setexpr(vid, 'index', \"%s['pos']\" % E)\n"
     "	tin = nodo(constantTOP, 'tinte', 5, 3)\n"
     "	setmenu(tin, 'outputresolution', 'custom'); setp(tin, 'resolutionw', ANCHO); setp(tin, 'resolutionh', ALTO)\n"
     "	setexpr(tin, 'colorr', \"1 + 0.2 * %s['tension'] + 0.1 * %s['rep']\" % (E, E))\n"
     "	setexpr(tin, 'colorg', \"1 - 0.25 * %s['tension'] + 0.0 * %s['rep']\" % (E, E))\n"
     "	setexpr(tin, 'colorb', \"1 - 0.3 * %s['tension'] - 0.35 * %s['rep']\" % (E, E))\n"
     "	mul = nodo(multiplyTOP, 'florero_tinte', 6, 2); mul.inputConnectors[0].connect(vid); mul.inputConnectors[1].connect(tin)\n"
     "	sobre = nodo(overTOP, 'florero_sobre_fondo', 7, 2); sobre.inputConnectors[0].connect(mul); sobre.inputConnectors[1].connect(gl)\n"
     "	fin = nodo(overTOP, 'con_hud', 7, 4)\n	fin.inputConnectors[0].connect(ht); fin.inputConnectors[1].connect(sobre)\n")
s = s.replace(a, b, 1)
s = s.replace("	setexpr(gl, 'vec1valuez', \"%s['energia']\" % E); setexpr(gl, 'vec1valuew', \"%s['cercania']\" % E)", "	setexpr(gl, 'vec1valuez', \"%s['energia']\" % E); setexpr(gl, 'vec1valuew', \"%s['cercania']\" % E)")
open(p, 'w', encoding='utf-8').write(s)
ast.parse(s)
for mm in re.finditer(r"(\w+) = r'''(.*?)'''", s, re.S):
	if mm.group(1) != 'SHADER':
		ast.parse(mm.group(2).replace('__R__', 'x').replace('__W__', '1').replace('__H__', '1'))
print('ok')
