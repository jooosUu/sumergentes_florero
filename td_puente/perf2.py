R = op('/project1/florero_arbol')
def snap():
	return {o.name: (o.totalCooks, o.cookTime, getattr(o, 'gpuCookTime', 0) or 0) for o in R.children if hasattr(o, 'totalCooks')}
a = snap()
def f():
	b = snap(); r = []
	for n in b:
		dc = b[n][0] - a[n][0]
		r.append((b[n][1] * dc if False else b[n][1] + (b[n][2]), n, dc, b[n][1], b[n][2]))
	r.sort(reverse=True)
	out = ['cuadros=120 (2 s a 60 fps)']
	for t, n, dc, cpu, gpu in r[:16]:
		out.append('%-22s cocinadas=%3d  ultima: cpu=%.2f gpu=%.2f' % (n, dc, cpu, gpu))
	open('C:/td_puente/q_out.txt','w').write('\n'.join(out))
run("args[0]()", f, delayFrames=120)
