R = op('/project1/florero_kinect'); S = R.op('logica').module.S; c = R.op('controles')
c.par.Mprueba = False; c.par.Hud = False
ETAPAS = [('calma', 0.05, -1, 0), ('miedo', 0.3, -1, 0), ('ira', 0.5, -1, 0), ('odio', 0.85, -1, 0), ('estalla', 1.0, 0.45, 0), ('kintsugi', 0.15, -1, 1.0)]
st = {'k': 0}
def fijar():
	n, t, b, rp = ETAPAS[st['k']]
	S['ten'] = t; S['boom'] = b; S['rep'] = rp; S['fade'] = 1.0
def uno():
	fijar(); run("args[0]()", guardar, delayFrames=3)
def guardar():
	fijar(); R.op('salida').save(r'C:/td_puente/etapa_%d.png' % st['k']); st['k'] += 1
	if st['k'] < len(ETAPAS): run("args[0]()", uno, delayFrames=2)
	else:
		S['boom'] = -1; S['rep'] = 0; S['ten'] = 0
		project.save(project.folder + '/florero_kinect.toe')
		open(r'C:/td_puente/q_out.txt','w').write('ok guardado')
uno()
