import time
R = op('/project1/florero_arbol')
rows = []
for o in R.findChildren(depth=1):
	try:
		if o.isTOP or o.isCHOP or o.isSOP or o.isDAT or o.isCOMP:
			t = o.cookTime * 1000 if hasattr(o, 'cookTime') else 0
			cg = o.gpuCookTime * 1000 if hasattr(o, 'gpuCookTime') else 0
			rows.append((t + cg, o.name, t, cg))
	except Exception:
		pass
rows.sort(reverse=True)
def f():
	r = []
	for tt, n, t, g in sorted([(o.cookTime*1000 + (getattr(o,'gpuCookTime',0) or 0)*1000, o.name, o.cookTime*1000, (getattr(o,'gpuCookTime',0) or 0)*1000) for o in R.children if hasattr(o,'cookTime')], reverse=True)[:14]:
		r.append('%-22s cpu=%.2fms gpu=%.2fms' % (n, t, g))
	open('C:/td_puente/q_out.txt','w').write('fps=%.1f  frame_ms=%.1f\n' % (project.cookRate, 1000.0 / max(1, op('/local/perform').par.fps if False else 1)) + '\n'.join(r))
run("args[0]()", f, delayFrames=60)
