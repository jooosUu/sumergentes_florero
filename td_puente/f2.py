import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_oscuro; importlib.reload(parche_oscuro)
R='/project1/florero_pantalla'
L=op(R+'/logica'); L.text=parche_oscuro.parchar(L.text)
open('C:/td_puente/q_out.txt','w').write('ok')
