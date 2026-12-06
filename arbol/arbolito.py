# SUMERGENTES - arbolito que crece y florece (Blender, procedural)
# Uso:  blender -b -P arbolito.py -- <carpeta_salida_blend>
# Frames: 1-270 crece (tronco, ramas, hojas) | 271-360 florece
# Fondo transparente: TouchDesigner lo compone y le pone efectos encima.
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SALIDA = argv[0] if argv else '//'
SEMILLA = int(argv[1]) if len(argv) > 1 else 11
F_CRECE, F_FLOR, F_FIN = 270, 271, 360
rnd = random.Random(SEMILLA)

# ------------------------------------------------------------------ escena limpia
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, F_FIN
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
	try:
		sc.render.engine = eng
		break
	except TypeError:
		pass
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
try:
	sc.eevee.taa_render_samples = 48
except Exception:
	pass
try:
	sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
	pass
world = bpy.data.worlds.new('mundo'); sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.025, 0.03, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.6

def col_nueva(nombre):
	c = bpy.data.collections.new(nombre); sc.collection.children.link(c); return c
C_RAMAS, C_HOJAS, C_FLORES = col_nueva('ramas'), col_nueva('hojas'), col_nueva('flores')

# ------------------------------------------------------------------ materiales
def mat_nuevo(nombre):
	m = bpy.data.materials.new(nombre); m.use_nodes = True
	return m, m.node_tree.nodes, m.node_tree.links

def mat_corteza(nombre, oscuro, claro, rugo):
	m, n, l = mat_nuevo(nombre)
	bsdf = n['Principled BSDF']
	tc = n.new('ShaderNodeTexCoord')
	ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 60; ns.inputs['Detail'].default_value = 8
	vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 140
	l.new(tc.outputs['Object'], ns.inputs['Vector']); l.new(tc.outputs['Object'], vo.inputs['Vector'])
	ramp = n.new('ShaderNodeValToRGB')
	ramp.color_ramp.elements[0].color = oscuro; ramp.color_ramp.elements[1].color = claro
	l.new(ns.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
	bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
	mx = n.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
	l.new(ns.outputs['Fac'], mx.inputs[0]); l.new(vo.outputs['Distance'], mx.inputs[1])
	l.new(mx.outputs[0], bump.inputs['Height']); l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
	bsdf.inputs['Roughness'].default_value = rugo
	return m

M_TRONCO = mat_corteza('corteza', (0.03, 0.02, 0.015, 1), (0.16, 0.11, 0.08, 1), 0.85)
M_RAMITA = mat_corteza('ramita', (0.05, 0.04, 0.02, 1), (0.2, 0.16, 0.08, 1), 0.7)

def mat_hoja():
	m, n, l = mat_nuevo('hoja')
	bsdf = n['Principled BSDF']
	oi = n.new('ShaderNodeObjectInfo')
	ramp = n.new('ShaderNodeValToRGB')
	e = ramp.color_ramp.elements
	e[0].color = (0.03, 0.12, 0.015, 1); e[1].color = (0.16, 0.32, 0.04, 1)
	mid = e.new(0.6); mid.color = (0.07, 0.22, 0.03, 1)
	l.new(oi.outputs['Random'], ramp.inputs['Fac'])
	# nervadura central mas clara
	tc = n.new('ShaderNodeTexCoord')
	sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs[0])
	ab = n.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; l.new(sep.outputs['Y'], ab.inputs[0])
	nerv = n.new('ShaderNodeMath'); nerv.operation = 'LESS_THAN'; nerv.inputs[1].default_value = 0.012
	l.new(ab.outputs[0], nerv.inputs[0])
	mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['Factor'].default_value = 0.0
	l.new(nerv.outputs[0], mix.inputs['Factor'])
	l.new(ramp.outputs['Color'], mix.inputs['A']); mix.inputs['B'].default_value = (0.35, 0.5, 0.12, 1)
	l.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
	bsdf.inputs['Roughness'].default_value = 0.65
	bsdf.inputs['Specular IOR Level'].default_value = 0.25
	try:
		bsdf.inputs['Subsurface Weight'].default_value = 0.0
		bsdf.inputs['Transmission Weight'].default_value = 0.0
	except KeyError:
		pass
	# translucidez (la luz de atras atraviesa la hoja)
	tr = n.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (0.25, 0.5, 0.05, 1)
	mixs = n.new('ShaderNodeMixShader'); mixs.inputs['Fac'].default_value = 0.35
	out = n['Material Output']
	l.new(bsdf.outputs[0], mixs.inputs[1]); l.new(tr.outputs[0], mixs.inputs[2]); l.new(mixs.outputs[0], out.inputs['Surface'])
	return m
M_HOJA = mat_hoja()

def mat_petalo():
	m, n, l = mat_nuevo('petalo')
	bsdf = n['Principled BSDF']
	tc = n.new('ShaderNodeTexCoord')
	ln = n.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(tc.outputs['Object'], ln.inputs[0])
	ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
	e[0].position = 0.0; e[0].color = (1.0, 0.92, 0.94, 1)
	e[1].position = 0.9; e[1].color = (0.9, 0.3, 0.52, 1)
	mid = e.new(0.35); mid.color = (1.0, 0.7, 0.8, 1)
	l.new(ln.outputs['Value'], ramp.inputs['Fac'])
	l.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
	bsdf.inputs['Roughness'].default_value = 0.5
	tr = n.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (1.0, 0.7, 0.8, 1)
	mixs = n.new('ShaderNodeMixShader'); mixs.inputs['Fac'].default_value = 0.4
	out = n['Material Output']
	l.new(bsdf.outputs[0], mixs.inputs[1]); l.new(tr.outputs[0], mixs.inputs[2]); l.new(mixs.outputs[0], out.inputs['Surface'])
	return m
M_PETALO = mat_petalo()

m, n, l = mat_nuevo('centro_flor')
n['Principled BSDF'].inputs['Base Color'].default_value = (1.0, 0.75, 0.15, 1)
n['Principled BSDF'].inputs['Roughness'].default_value = 0.6
M_CENTRO = m

# ------------------------------------------------------------------ mallas base: hoja y flor
def malla_hoja():
	me = bpy.data.meshes.new('hoja'); bm = bmesh.new()
	NU, NV = 14, 6
	verts = []
	for i in range(NU + 1):
		u = i / NU
		w = 0.38 * (math.sin(math.pi * min(1.0, u * 1.03)) ** 0.85) * (1 - 0.25 * u)
		fila = []
		for j in range(NV + 1):
			v = (j / NV) * 2 - 1
			x = u; y = v * w
			z = 0.09 * abs(v) * w * 3 - 0.18 * u * u          # pliegue central + se curva hacia abajo
			fila.append(bm.verts.new((x, y, z)))
		verts.append(fila)
	for i in range(NU):
		for j in range(NV):
			bm.faces.new((verts[i][j], verts[i + 1][j], verts[i + 1][j + 1], verts[i][j + 1]))
	bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
	bm.to_mesh(me); bm.free()
	for p in me.polygons: p.use_smooth = True
	me.materials.append(M_HOJA)
	return me
ME_HOJA = malla_hoja()

def malla_flor():
	me = bpy.data.meshes.new('flor'); bm = bmesh.new()
	for k in range(5):
		a0 = 2 * math.pi * k / 5
		NU, NV = 6, 4
		vs = []
		for i in range(NU + 1):
			u = i / NU
			w = 0.5 * math.sin(math.pi * min(1, u * 0.95 + 0.05)) ** 0.7 * (0.55 + 0.45 * u)
			fila = []
			for j in range(NV + 1):
				v = (j / NV) * 2 - 1
				lx, ly = 0.08 + u * 0.92, v * w * 0.55
				z = 0.25 * u * u - 0.05 * abs(v)               # copa
				x = lx * math.cos(a0) - ly * math.sin(a0); y = lx * math.sin(a0) + ly * math.cos(a0)
				fila.append(bm.verts.new((x, y, z)))
			vs.append(fila)
		for i in range(NU):
			for j in range(NV):
				f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])); f.material_index = 0
	# centro
	c = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.12)
	for v in c['verts']: v.co.z += 0.06
	for f in bm.faces:
		if all(v in c['verts'] for v in f.verts): f.material_index = 1
	bm.to_mesh(me); bm.free()
	for p in me.polygons: p.use_smooth = True
	me.materials.append(M_PETALO); me.materials.append(M_CENTRO)
	return me
ME_FLOR = malla_flor()

# ------------------------------------------------------------------ crecimiento del arbol
RAMAS, HOJAS, FLORES = [], [], []
MAXD = 4
HIJOS = {0: (4, 5), 1: (3, 4), 2: (2, 3), 3: (2, 3)}
SUBE = {0: 0.05, 1: 0.012, 2: 0.004, 3: -0.004, 4: -0.012}
AUREO = math.pi * (3 - math.sqrt(5))

def perpendicular(d):
	a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
	return d.cross(a).normalized()

def crecer(pos, d, largo, radio, prof, t, azimut0, padre=-1):
	n = max(4, int(largo / 0.05))
	paso = largo / n
	puntos, tiempos = [(pos.copy(), radio)], [t]
	p = pos.copy(); d = d.normalized()
	for i in range(n):
		d = (d + Vector((rnd.gauss(0, 0.09), rnd.gauss(0, 0.09), rnd.gauss(0, 0.06))) + Vector((0, 0, SUBE[prof]))).normalized()
		if prof == 0:
			d = (d + Vector((0, 0, 0.15))).normalized()
		p = p + d * paso
		r = radio * (1 - 0.82 * ((i + 1) / n) ** 0.8)
		t += paso * (1.0 + 0.35 * prof)
		puntos.append((p.copy(), r)); tiempos.append(t)
	RAMAS.append(dict(puntos=puntos, tiempos=tiempos, prof=prof, padre=padre))
	yo = len(RAMAS) - 1
	# hojas a lo largo de ramas finas
	if prof >= 2 or (prof == 1 and largo < 0.5):
		for i in range(1, n + 1):
			if rnd.random() < 0.85:
				for _ in range(rnd.choice((1, 2, 2))):
					HOJAS.append((puntos[i][0], d.copy(), tiempos[i], prof))
	# flores en las puntas y ramas finas
	if prof >= 2:
		for _ in range(rnd.choice((1, 2, 3))):
			FLORES.append((puntos[-1][0], d.copy(), yo))
		if prof >= 3 and rnd.random() < 0.6:
			k = rnd.randrange(n // 2, n)
			FLORES.append((puntos[k][0], d.copy(), yo))
	if prof < MAXD:
		nh = rnd.randint(*HIJOS[prof])
		for j in range(nh):
			u = rnd.uniform(0.45, 0.95) if prof == 0 else rnd.uniform(0.3, 0.95)
			k = max(1, min(n, int(u * n)))
			az = azimut0 + j * AUREO * 2 + rnd.uniform(-0.3, 0.3)
			ang = rnd.uniform(0.8, 1.2) if prof == 0 else rnd.uniform(0.5, 0.95)
			eje = perpendicular(d)
			eje.rotate(Quaternion(d, az))
			nd = d.copy(); nd.rotate(Quaternion(eje, ang))
			crecer(puntos[k][0], nd, largo * (rnd.uniform(0.95, 1.2) if prof == 0 else rnd.uniform(0.62, 0.82)) * (1 - 0.25 * u), puntos[k][1] * 0.78, prof + 1, tiempos[k], az, yo)
	# prolongacion del tronco (lider)
	if prof == 0:
		return

crecer(Vector((0, 0, -0.25)), Vector((0.05, 0, 1)), 1.05, 0.085, 0, 0.0, rnd.uniform(0, 6.28))

TMAX = max(t for r in RAMAS for t in r['tiempos'])
def frame_de(t):
	return 1 + (t / TMAX) * (F_CRECE - 6)

# ------------------------------------------------------------------ objetos: ramas (curvas que crecen)
for idx, r in enumerate(RAMAS):
	cu = bpy.data.curves.new('rama%03d' % idx, 'CURVE'); cu.dimensions = '3D'
	cu.bevel_depth = 1.0; cu.bevel_resolution = 6; cu.resolution_u = 12
	cu.use_fill_caps = True
	cu.bevel_factor_mapping_end = 'SPLINE'
	sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(r['puntos']) - 1)
	sp.use_smooth = True
	for bp, (p, rad) in zip(sp.bezier_points, r['puntos']):
		bp.co = p; bp.radius = rad
		bp.handle_left_type = bp.handle_right_type = 'AUTO'
	ob = bpy.data.objects.new('rama%03d' % idx, cu); C_RAMAS.objects.link(ob)
	cu.materials.append(M_TRONCO if r['prof'] <= 1 else M_RAMITA)
	f0, f1 = frame_de(r['tiempos'][0]), frame_de(r['tiempos'][-1])
	cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=f0)
	cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=f1)
	ob.hide_render = True; ob.keyframe_insert('hide_render', frame=max(1, f0 - 0.5))
	ob.hide_render = False; ob.keyframe_insert('hide_render', frame=f0 + 0.01)

# ------------------------------------------------------------------ hojas
def orientar(ob, eje_x, normal_aprox):
	x = eje_x.normalized()
	z = (normal_aprox - x * normal_aprox.dot(x))
	if z.length < 1e-4:
		z = perpendicular(x)
	z.normalize(); y = z.cross(x)
	ob.matrix_world = Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Identity(4)

for idx, (p, d, t, prof) in enumerate(HOJAS):
	ob = bpy.data.objects.new('hoja%04d' % idx, ME_HOJA); C_HOJAS.objects.link(ob)
	lado = perpendicular(d); lado.rotate(Quaternion(d, rnd.uniform(0, 6.283)))
	dir_hoja = (lado * 0.9 + d * 0.55 + Vector((0, 0, rnd.uniform(-0.35, 0.1)))).normalized()
	orientar(ob, dir_hoja, Vector((rnd.uniform(-0.3, 0.3), -0.4, 1)))
	ob.location = p
	tam = rnd.uniform(0.09, 0.15) * (1.15 if prof <= 2 else 1.0)
	f0 = frame_de(t) + rnd.uniform(0, 9)
	ob.scale = (0.001,) * 3; ob.keyframe_insert('scale', frame=f0)
	ob.scale = (tam,) * 3; ob.keyframe_insert('scale', frame=f0 + 22)

# ------------------------------------------------------------------ flores (frames 121-160)
FLOR_FRAME = []
for idx, (p, d, _r) in enumerate(FLORES):
	ob = bpy.data.objects.new('flor%03d' % idx, ME_FLOR); C_FLORES.objects.link(ob)
	normal = (d + Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.9, -0.2), rnd.uniform(-0.3, 0.5)))).normalized()
	orientar(ob, perpendicular(normal), normal)
	ob.location = p + Vector((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.02, 0.03)))
	tam = rnd.uniform(0.06, 0.09)
	f0 = F_FLOR + rnd.uniform(0, 60)
	FLOR_FRAME.append(f0)
	ob.scale = (0.001,) * 3; ob.keyframe_insert('scale', frame=f0)
	ob.scale = (tam * 1.08,) * 3; ob.keyframe_insert('scale', frame=f0 + 20)
	ob.scale = (tam,) * 3; ob.keyframe_insert('scale', frame=f0 + 28)

# ------------------------------------------------------------------ luces y camara
def luz(nombre, tipo, pos, energia, color, tam=1.0, mirar=(0, 0, 1.2)):
	ld = bpy.data.lights.new(nombre, tipo); ld.energy = energia; ld.color = color
	if tipo == 'AREA': ld.size = tam
	ob = bpy.data.objects.new(nombre, ld); sc.collection.objects.link(ob)
	ob.location = pos
	dvec = Vector(mirar) - Vector(pos)
	ob.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
luz('clave', 'AREA', (-3.0, -4.0, 4.0), 900, (1.0, 0.92, 0.82), 3.0)
luz('relleno', 'AREA', (4.0, -3.0, 1.5), 180, (0.7, 0.8, 1.0), 4.0)
luz('contra_izq', 'AREA', (-3.0, 3.5, 3.0), 1200, (0.75, 0.9, 1.0), 2.0)
luz('contra_der', 'AREA', (3.2, 3.0, 2.2), 1000, (1.0, 0.85, 0.7), 2.0)

cd = bpy.data.cameras.new('cam'); cd.lens = 50
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
# encuadre automatico: la base del tronco en el borde de abajo, el arbol llena ~92 % del alto
pts = [p for r in RAMAS for p, _ in r['puntos']]
zmax = max(p.z for p in pts) + 0.18
xmax = max(abs(p.x) for p in pts) + 0.18
alto = max(zmax / 0.93, (2 * xmax) / (16 / 9) / 0.96)
mitad = alto / 2
dist = mitad / math.tan(math.atan(0.5 * cd.sensor_width * 9 / 16 / cd.lens))
cam.location = (0, -dist, mitad - 0.02); cam.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam

# ------------------------------------------------------------------ puntos de tracking para TouchDesigner
import json
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
def pantalla(co):
	v = world_to_camera_view(sc, cam, co)
	return round(v.x, 4), round(v.y, 4)
puntos_tr = []
for i, r in enumerate(RAMAS):
	if r['prof'] == 0:
		continue
	x, y = pantalla(r['puntos'][-1][0])
	puntos_tr.append(dict(id=i, tipo='rama', x=x, y=y, f=round(frame_de(r['tiempos'][-1]), 1), prof=r['prof'], padre=r['padre']))
for i, ((p, d, rid), f0) in enumerate(zip(FLORES, FLOR_FRAME)):
	if i % 4 == 0:
		x, y = pantalla(p)
		puntos_tr.append(dict(id=1000 + i, tipo='flor', x=x, y=y, f=round(f0 + 12, 1), prof=5, padre=rid))
# base del tronco y uniones (para las lineas del esqueleto)
for i, r in enumerate(RAMAS):
	x, y = pantalla(r['puntos'][0][0])
	r['base_xy'] = (x, y)
json.dump(dict(frames=F_FIN, crece=F_CRECE, puntos=puntos_tr,
               ramas=[dict(id=i, padre=r['padre'], base=r['base_xy'], punta=pantalla(r['puntos'][-1][0]),
                           f0=round(frame_de(r['tiempos'][0]), 1), f1=round(frame_de(r['tiempos'][-1]), 1), prof=r['prof']) for i, r in enumerate(RAMAS)]),
          open(SALIDA + '/tracking.json', 'w'), indent=0)

bpy.ops.wm.save_as_mainfile(filepath=SALIDA + '/arbolito.blend')
print('ARBOLITO OK ramas=%d hojas=%d flores=%d' % (len(RAMAS), len(HOJAS), len(FLORES)))
