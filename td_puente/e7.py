import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_nomanual; importlib.reload(parche_nomanual)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_nomanual.parchar(L.text)
open('C:/td_puente/q_out.txt','w').write('ok')
