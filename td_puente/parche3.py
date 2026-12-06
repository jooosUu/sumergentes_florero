def parchar3(s):
	a = "		if u >= 0.95 and crec > 0.92:"
	b = "		if u >= 0.95 and crec > 0.92 and S.get('encoge', 0.0) < 0.05:"
	assert a in s
	return s.replace(a, b)
