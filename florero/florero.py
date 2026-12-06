# SUMERGENTES - florero 3D que se agrieta y estalla (Blender, procedural)
# Uso:  blender -b --factory-startup -P florero.py -- <carpeta_salida>
# Frames 1-120: las fisuras se abren (el barro se separa y brilla por dentro).
# Frames 121-240: estalla; los pedazos salen volando y caen. (TouchDesigner reproduce hacia atras para reparar.)
import bpy, bmesh, math, random, sys
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SALIDA = argv[0] if argv else '//'
rnd = random.Random(5)
F_GRIETA, F_FIN = 120, 240
MODO = argv[1] if len(argv) > 1 else 'estalla'      # estalla | caida | espiral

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
world.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.005, 0.005, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.3

# ------------------------------------------------------------------ forma del florero (la de la foto del usuario)
ALTO = 2.0
def perfil(y):               # y: 0 boca .. 1 base  ->  semi-ancho relativo a la altura
	if y < 0.36:
		w = 0.145
	elif y < 0.52:
		t = (y - 0.36) / 0.16
		w = 0.145 + (0.265 - 0.145) * (t * t * (3 - 2 * t))
	else:
		w = 0.265 - 0.02 * min(1.0, (y - 0.52) / 0.48)
	base = max(0.0, min(1.0, (y - 0.94) / 0.06))
	return w * (1 - 0.18 * base * base)

SEG, ANILLOS = 56, 90
bm = bmesh.new()
filas = []
for i in range(ANILLOS + 1):
	y = i / ANILLOS
	r = perfil(y) * ALTO * (1 + 0.0045 * math.sin(y * 230) + 0.003 * math.sin(y * 91 + 1.0))     # anillos del torno
	z = (0.5 - y) * ALTO
	# redondeo suave del borde de la boca y de la base
	if i == 0:
		r *= 0.0
	fila = [bm.verts.new((r * math.cos(2 * math.pi * k / SEG), r * math.sin(2 * math.pi * k / SEG), z)) for k in range(SEG)]
	filas.append(fila)
for i in range(ANILLOS):
	for k in range(SEG):
		a, b = filas[i][k], filas[i][(k + 1) % SEG]
		c, d = filas[i + 1][(k + 1) % SEG], filas[i + 1][k]
		if i == 0:
			bm.faces.new((a, c, d))
		else:
			bm.faces.new((a, b, c, d))
bm.faces.new(filas[-1][::-1])
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# subdividir para que los cortes sean suaves
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

# ------------------------------------------------------------------ materiales
def mat(nombre):
	m = bpy.data.materials.new(nombre); m.use_nodes = True
	return m, m.node_tree.nodes, m.node_tree.links

m_barro, n, l = mat('barro')
b = n['Principled BSDF']
tc = n.new('ShaderNodeTexCoord')
ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 7; ns.inputs['Detail'].default_value = 6
nf = n.new('ShaderNodeTexNoise'); nf.inputs['Scale'].default_value = 140; nf.inputs['Detail'].default_value = 3
l.new(tc.outputs['Object'], ns.inputs['Vector']); l.new(tc.outputs['Object'], nf.inputs['Vector'])
ramp = n.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.16, 0.055, 0.025, 1); ramp.color_ramp.elements[1].color = (0.42, 0.17, 0.085, 1)
l.new(ns.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], b.inputs['Base Color'])
bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
l.new(nf.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
b.inputs['Roughness'].default_value = 0.88
# motas minerales (granos claros y oscuros del barro)
vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420
l.new(tc.outputs['Object'], vo.inputs['Vector'])
mot = n.new('ShaderNodeMath'); mot.operation = 'LESS_THAN'; mot.inputs[1].default_value = 0.07
l.new(vo.outputs['Distance'], mot.inputs[0])
mixc = n.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; mixc.inputs['B'].default_value = (0.09, 0.03, 0.015, 1)
l.new(mot.outputs[0], mixc.inputs['Factor']); l.new(ramp.outputs['Color'], mixc.inputs['A'])
l.new(mixc.outputs['Result'], b.inputs['Base Color'])

m_corte, n2, l2 = mat('corte')
b2 = n2['Principled BSDF']
b2.inputs['Base Color'].default_value = (0.12, 0.04, 0.03, 1)
b2.inputs['Roughness'].default_value = 0.9
b2.inputs['Emission Color'].default_value = (1.0, 0.2, 0.06, 1)
b2.inputs['Emission Strength'].default_value = 0.0
b2.inputs['Emission Strength'].keyframe_insert('default_value', frame=1)
b2.inputs['Emission Strength'].default_value = 2.2
b2.inputs['Emission Strength'].keyframe_insert('default_value', frame=F_GRIETA)
b2.inputs['Emission Strength'].default_value = 1.0
b2.inputs['Emission Strength'].keyframe_insert('default_value', frame=F_FIN)

# ------------------------------------------------------------------ fractura (voronoi con planos)
NUM = 38
semillas = []
while len(semillas) < NUM:
	p = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-1.0, 1.0)))
	y = 0.5 - p.z / ALTO
	if math.hypot(p.x, p.y) < perfil(y) * ALTO * 1.05:
		semillas.append(p)

coleccion = bpy.data.collections.new('pedazos'); sc.collection.children.link(coleccion)
pedazos = []
for i, si in enumerate(semillas):
	c = bm.copy()
	for j, sj in enumerate(semillas):
		if i == j:
			continue
		normal = (sj - si).normalized()
		punto = (si + sj) / 2
		geom = c.verts[:] + c.edges[:] + c.faces[:]
		res = bmesh.ops.bisect_plane(c, geom=geom, plane_co=punto, plane_no=normal, dist=1e-6, clear_outer=True, clear_inner=False)
		if not c.faces:
			break
	if len(c.faces) < 4:
		c.free(); continue
	frontera = [e for e in c.edges if len(e.link_faces) == 1]
	if frontera:
		try:
			r2 = bmesh.ops.holes_fill(c, edges=frontera, sides=0)
			for f in r2['faces']:
				f.material_index = 1
		except Exception:
			pass
	bmesh.ops.recalc_face_normals(c, faces=c.faces[:])
	me = bpy.data.meshes.new('pedazo%02d' % i)
	c.to_mesh(me); c.free()
	for p in me.polygons: p.use_smooth = False
	me.materials.append(m_barro); me.materials.append(m_corte)
	ob = bpy.data.objects.new('pedazo%02d' % i, me); coleccion.objects.link(ob)
	# origen en el centro del pedazo
	cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
	for v in me.vertices: v.co -= cen
	ob.location = cen
	pedazos.append(ob)
bm.free()
print('pedazos:', len(pedazos))

# ------------------------------------------------------------------ animacion
for ob in pedazos:
	c0 = ob.location.copy()
	radial = Vector((c0.x, c0.y, 0.0))
	radial = radial.normalized() if radial.length > 1e-3 else Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized()
	dirv = (radial + Vector((0, 0, 0.35 * rnd.uniform(0.3, 1.5)))).normalized()
	ob.scale = (1.004, 1.004, 1.004); ob.keyframe_insert('scale', frame=1)
	ob.keyframe_insert('location', frame=1)
	ob.rotation_euler = (0, 0, 0)
	ob.keyframe_insert('rotation_euler', frame=1)
	# fisuras: se separan un poco y vibran
	gap = 0.025 + 0.02 * rnd.random()
	ob.location = c0 + dirv * gap
	ob.rotation_euler = Euler((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03)))
	ob.keyframe_insert('location', frame=F_GRIETA)
	ob.keyframe_insert('rotation_euler', frame=F_GRIETA)
	ob.scale = (1, 1, 1); ob.keyframe_insert('scale', frame=F_GRIETA)
	# estallido: trayectoria con gravedad (30 fps)
	retraso = 0.0
	if MODO == 'caida':                      # se desmorona hacia abajo, de arriba hacia abajo (en cascada)
		v0 = Vector((rnd.gauss(0, 0.45) + radial.x * 0.4, rnd.gauss(0, 0.3) + radial.y * 0.3 - 0.4, rnd.uniform(-0.6, 0.2)))
		retraso = max(0.0, (c0.z + 1.0) / 2.0) * 0.0 + (1.0 - (c0.z + 1.0) / 2.0) * 0.9 * 0 + ((1.0 - (c0.z + 1.0) / 2.0)) * 1.4
		spin = Vector((rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5)))
	elif MODO == 'espiral':                  # los pedazos giran alrededor del eje y se abren como remolino
		tang = Vector((-radial.y, radial.x, 0.0))
		v0 = tang * (2.6 + 1.6 * rnd.random()) + radial * (1.2 + 1.5 * rnd.random()) + Vector((0, -0.6 * rnd.random(), 1.4 + 1.6 * rnd.random()))
		spin = Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9)))
	else:
		vel = 2.2 + 3.0 * rnd.random()
		v0 = dirv * vel + Vector((0, -1.2 * rnd.random(), 1.0 * rnd.random()))
		spin = Vector((rnd.uniform(-5, 5), rnd.uniform(-5, 5), rnd.uniform(-5, 5)))
	for f in range(F_GRIETA + 6, F_FIN + 1, 6):
		t = max(0.0, (f - F_GRIETA) / 30.0 - retraso)
		ob.location = c0 + dirv * gap + v0 * t + Vector((0, 0, -0.5 * 6.0 * t * t))
		ob.rotation_euler = Euler((spin.x * t, spin.y * t, spin.z * t))
		k = 1.0 - max(0.0, min(1.0, (t - 3.0) / 1.0))
		ob.scale = (k, k, k)
		ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f); ob.keyframe_insert('scale', frame=f)

# ------------------------------------------------------------------ luces y camara
def luz(nombre, tipo, pos, energia, color, tam=1.0):
	ld = bpy.data.lights.new(nombre, tipo); ld.energy = energia; ld.color = color
	if tipo == 'AREA': ld.size = tam
	ob = bpy.data.objects.new(nombre, ld); sc.collection.objects.link(ob)
	ob.location = pos
	ob.rotation_euler = (Vector((0, 0, 0)) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
luz('clave', 'AREA', (-4.0, -5.0, 3.0), 420, (1.0, 0.85, 0.7), 3.0)
luz('contra_roja', 'AREA', (4.0, 3.0, 1.0), 900, (1.0, 0.15, 0.1), 2.0)
luz('relleno', 'AREA', (3.0, -5.0, -1.0), 90, (0.7, 0.8, 1.0), 4.0)
cd = bpy.data.cameras.new('cam'); cd.lens = 70
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam)
dist = (ALTO * 1.0 / 0.86 / 2) / math.tan(math.atan(0.5 * cd.sensor_width * 9 / 16 / cd.lens))
cam.location = (0, -dist, 0.0); cam.rotation_euler = (math.radians(90), 0, 0)
sc.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=SALIDA + '/florero_' + MODO + '.blend')
print('FLORERO OK', len(pedazos))
