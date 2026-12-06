import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_j; importlib.reload(parche_j)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_j.parchar(L.text)
S=mod(R+'/logica').S
S['manual']=True; S['sim_puesto']=True; S['puesto']=True
open('C:/td_puente/q_out.txt','w').write('ok manual')
