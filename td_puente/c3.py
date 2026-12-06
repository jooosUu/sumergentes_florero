exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_agua.py', encoding='utf-8').read())
R = op('/project1/florero_agua')
R.op('controles').par.Congelar = True
e = R.op('estado'); e.par.value0 = 0.6; e.par.value1 = 0.3; e.par.value5 = 1.0; e.par.value3 = 0.3
run("op('/project1/florero_agua/salida').save('C:/td_puente/f_seco2.png'); open('C:/td_puente/q_out.txt','w').write(open('C:/td_puente/log_agua.txt').read())", delayFrames=20)
