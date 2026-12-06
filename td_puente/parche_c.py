def parchar(s):
	a = "	kj = op(R + '/teclado_j')\n	jn = kj[0].eval() > 0.5 if kj.numChans else False\n"
	b = ("	kj = op(R + '/teclado_j')\n	jn = kj[0].eval() > 0.5 if kj.numChans else False\n"
	     "	cn = kj[1].eval() > 0.5 if kj.numChans > 1 else False          # tecla C = calibrar la base vacia\n"
	     "	if cn and not S.get('c_prev'):\n"
	     "		try:\n			S['ref'] = op(R + '/kin_depth').numpyArray()[..., 0].astype(np.float32); S['calibrado_t'] = absTime.seconds\n"
	     "		except Exception:\n			pass\n"
	     "	S['c_prev'] = cn\n")
	assert a in s
	return s.replace(a, b)
