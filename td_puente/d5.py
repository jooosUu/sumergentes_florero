import numpy as np
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
m=S['acum']; a=op(R+'/kin_depth').numpyArray()[...,0]
g=(m>0.8)
h,w=g.shape
c=g[:h//8*8,:w//8*8].reshape(h//8,8,w//8,8).mean((1,3))
out='\n'.join(''.join('#' if v>0.5 else ('+' if v>0.1 else '.') for v in r) for r in c)
out+='\nref zeros %.2f cur zeros %.2f'%((S['ref']==0).mean(),(a==0).mean())
open('C:/td_puente/q_out.txt','w').write(out)
