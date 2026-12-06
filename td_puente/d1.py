import numpy as np
R='/project1/florero_pantalla'
a=op(R+'/kin_depth').numpyArray()[...,0].astype(np.float32)
q=np.percentile(a,[1,5,25,50,75,95,99])
L=mod(R+'/logica')
ref=L.S['ref']
out='shape %s pct %s\n'%(a.shape,np.round(q,3))
# mapa grueso 8x8 de profundidad actual
h,w=a.shape
g=a[:h//8*8,:w//8*8].reshape(8,h//8,8,w//8).mean((1,3))
out+=str(np.round(g,2))
open('C:/td_puente/q_out.txt','w').write(out)
