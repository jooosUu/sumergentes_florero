import sys
sys.path.insert(0,'C:/td_puente')
import importlib, parche_auto
importlib.reload(parche_auto)
R='/project1/florero_pantalla'
L=op(R+'/logica')
L.text = parche_auto.parchar(L.text)
L.par.language
S=mod(R+'/logica').S
S['acum']=None
open('C:/td_puente/q_out.txt','w').write('ok parche; ref=%s'%(S['ref'] is not None))
