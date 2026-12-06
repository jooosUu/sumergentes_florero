import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_auto2; importlib.reload(parche_auto2)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_auto2.parchar(L.text)
S=mod(R+'/logica').S
import numpy as np
S['ref']=op(R+'/kin_depth').numpyArray()[...,0].astype(np.float32)
S['puesto']=False
open('C:/td_puente/q_out.txt','w').write('ok')
