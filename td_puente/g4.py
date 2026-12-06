import sys,importlib
sys.path.insert(0,'C:/td_puente')
import parche_congela; importlib.reload(parche_congela)
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
g={k:S.get(k) for k in ('ref','excl')}
L=op(R+'/logica'); L.text=parche_congela.parchar(L.text)
S2=mod(R+'/logica').S
S2['ref']=g['ref']; S2['ref_id']=g['ref']; S2['excl']=g['excl']; S2['n_pico']=2500; S2['puesto']=True; S2['t_ref']=-100; S2['n_inst']=2500
open('C:/td_puente/q_out.txt','w').write('ok')
