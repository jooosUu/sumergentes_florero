import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_color; importlib.reload(parche_color)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_color.parchar2(L.text)
S=mod(R+'/logica').S
S['manual']=False; S['ref']=None; S['ref_id']=None; S['acum']=None
open('C:/td_puente/q_out.txt','w').write('ok, image=%s'%op(R+'/kin_depth').par.image.eval())
