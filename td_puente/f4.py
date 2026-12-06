import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_hist; importlib.reload(parche_hist)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_hist.parchar(L.text)
open('C:/td_puente/q_out.txt','w').write('ok')
