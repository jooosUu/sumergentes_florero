import time
f0 = absTime.frame; t0 = time.time()
def f():
	open('C:/td_puente/q_out.txt','w').write('fps reales = %.1f' % ((absTime.frame - f0) / (time.time() - t0)))
run("args[0]()", f, delayFrames=240)
