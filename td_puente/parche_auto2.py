def parchar(s):
	a = "	S['area_est'] = n\n	return n > (40 if not S['puesto'] else 20)\n"
	b = ("	if S.get('ref_id') is not S['ref']:                  # base nueva: 4 s para aprender el ruido fijo y excluirlo\n"
	     "		S['ref_id'] = S['ref']; S['t_ref'] = absTime.seconds; S['excl'] = None; S['acum'] = None\n"
	     "		return S['puesto']\n"
	     "	if absTime.seconds - S['t_ref'] < 4.0:\n"
	     "		S['excl'] = m > 0.2\n"
	     "		return False if S['puesto'] is False else S['puesto']\n"
	     "	ex = S.get('excl')\n"
	     "	n = int(((m > 0.8) & ~ex).sum()) if ex is not None and ex.shape == m.shape else int((m > 0.8).sum())\n"
	     "	S['area_est'] = n\n	return n > (40 if not S['puesto'] else 20)\n")
	assert a in s
	return s.replace(a, b).replace("	n = int((m > 0.8).sum())\n	if S.get('ref_id')", "	if S.get('ref_id')")
