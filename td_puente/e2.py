R='/project1/florero_pantalla'
o=op(R+'/kin_depth')
o.par.image='ir'
open('C:/td_puente/q_out.txt','w').write('color set '+str(o.par.image.eval()))
