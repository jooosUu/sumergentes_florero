import numpy as np
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
S['ref']=op(R+'/kin_depth').numpyArray()[...,0].astype(np.float32)
S['puesto']=False
open('C:/td_puente/q_out.txt','w').write('calibrado shape %s'%(S['ref'].shape,))
