import numpy as np
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
o=op(R+'/kin_depth'); o.save('C:/td_puente/kc2.png')
a=o.numpyArray()[...,0]; ref=S['ref']
h,w=a.shape
d=np.abs(a-ref)[:h//8*8,:w//8*8].reshape(h//8,8,w//8,8).mean((1,3))
m=S['acum']
g=(m>0.8)
c=g[:h//80*10,:].shape
out='area_est=%s puesto=%s excl=%s\n'%(S.get('area_est'),S['puesto'],None if S.get('excl') is None else int(S['excl'].sum()))
bs=max(1,h//100); mm=m
hh,ww=mm.shape
cc=mm[:hh//6*6,:ww//10*10].reshape(hh//6,6,ww//10,10).mean((1,3)) if False else mm[::6,::8]
out+='\n'.join(''.join('#' if v>0.8 else ('+' if v>0.3 else '.') for v in r) for r in cc)
open('C:/td_puente/q_out.txt','w').write(out)
