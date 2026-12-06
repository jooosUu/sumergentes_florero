R='/project1/florero_pantalla'
p=op(R)
n=p.op('kin_prof') or p.create(kinectTOP,'kin_prof')
n.par.image='depth'; n.par.active=True
open('C:/td_puente/q_out.txt','w').write('creado %s'%n.path)
