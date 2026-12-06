R = op('/project1/florero_pantalla'); k = R.op('kinect'); L = R.op('logica').module
log = []
def leer(t):
	v = {x.name: round(x.eval(), 2) for x in k.chans() if x.name.startswith('p1/head:') or x.name.startswith('p1/spinebase:') or x.name.startswith('p1/hand_l:') or x.name.startswith('p1/hand_r:') or x.name.startswith('p1/foot_l:')}
	log.append('%s %s | heads=%s' % (t, v, [(p, round(x, 2), round(y, 2)) for p, x, y in L.S['heads']]))
for t, d in (('t0', 1), ('t2', 120), ('t4', 240)):
	run("args[0]('%s')" % t, leer, delayFrames=d)
def fin(): open('C:/td_puente/q_out.txt','w').write('\n'.join(log) + '\nAlcancex=%.2f' % R.op('controles').par.Alcancex.eval())
run("args[0]()", fin, delayFrames=250)
