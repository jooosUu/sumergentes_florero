# vaiven: el arbol (y su tracking) se mece desde la base del tronco, como con viento suave
import traceback
try:
	R = op('/project1/florero_arbol')
	R.op('controles').par.Usarserial = True
	VAI = "(math.sin(absTime.seconds * 0.7) * 0.55 + math.sin(absTime.seconds * 1.9 + 1.3) * 0.18) * (1 - op('%s/estado')['seco'] * 0.7)" % R.path
	def meter(origen, destino, entrada, nombre, x, y):
		t = R.op(nombre) or R.create(transformTOP, nombre)
		t.nodeX, t.nodeY = x, y
		t.inputConnectors[0].connect(R.op(origen))
		t.par.rotate.expr = VAI; t.par.rotate.mode = ParMode.EXPRESSION
		t.par.px = 0.5; t.par.py = 0.0
		try:
			t.par.extend = 'zero'
		except Exception:
			pass
		R.op(destino).inputConnectors[entrada].connect(t)
	meter('arbol_color', 'arbol_sobre_fondo', 0, 'vaiven_arbol', 700, -600)
	meter('render_tracking', 'con_tracking', 1, 'vaiven_tracking', 1600, -1350)
	meter('texto_tracking', 'con_texto', 0, 'vaiven_texto', 1600, -1650)
	v = R.op('ventana'); v.par.winopen.pulse()
	open('C:/td_puente/q_out.txt', 'w').write('ok vaiven, serial=%s, ventana abierta' % R.op('controles').par.Usarserial.eval())
except Exception:
	open('C:/td_puente/q_out.txt', 'w').write(traceback.format_exc())
