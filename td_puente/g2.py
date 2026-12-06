import numpy as np
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
a=op(R+'/kin_depth').numpyArray()[...,0].astype(np.float32); ref=S['ref']; h,w=a.shape; bs=max(1,h//100)
d=np.maximum(ref-a,0)[:h//bs*bs,:w//bs*bs].reshape(h//bs,bs,w//bs,bs).mean((1,3))
inst=int((d>0.25).sum())
open('C:/td_puente/q_out.txt','w').write('puesto=%s pico=%s inst=%s acum=%s'%(S['puesto'],S.get('n_pico'),inst,S.get('area_est')))
