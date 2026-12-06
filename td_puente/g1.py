import sys,importlib,numpy as np
sys.path.insert(0,'C:/td_puente')
import parche_rapido; importlib.reload(parche_rapido)
R='/project1/florero_pantalla'
S=mod(R+'/logica').S
g={k:S.get(k) for k in ('ref','excl','n_pico','puesto','t_ref')}
L=op(R+'/logica'); L.text=parche_rapido.parchar(L.text)
S2=mod(R+'/logica').S
S2['ref']=g['ref']; S2['ref_id']=g['ref']; S2['excl']=g['excl']; S2['n_pico']=g['n_pico'] or 0; S2['puesto']=bool(g['puesto']); S2['t_ref']=-100
open('C:/td_puente/q_out.txt','w').write('ok puesto=%s pico=%s'%(S2['puesto'],S2['n_pico']))
