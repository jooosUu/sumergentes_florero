exec(open('G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/scripts/construir_agua.py', encoding='utf-8').read())
R = op('/project1/florero_agua')
R.op('controles').par.Congelar = True
e = R.op('estado')
def a(): e.par.value0 = 0.85; e.par.value1 = 0.8; e.par.value5 = 0.0; e.par.value3 = 0.0
def b(): R.op('salida').save('C:/td_puente/v_vivo.png'); e.par.value0 = 0.6; e.par.value1 = 0.3; e.par.value5 = 1.0; e.par.value3 = 0.3
def c(): R.op('salida').save('C:/td_puente/v_seco.png'); open('C:/td_puente/q_out.txt','w').write(open('C:/td_puente/log_agua.txt').read())
a(); run("args[0]()", b, delayFrames=20); run("args[0]()", c, delayFrames=40)
