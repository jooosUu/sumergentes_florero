R='/project1/florero_pantalla'
S=mod(R+'/logica').S
e=op(R+'/estado')
open('C:/td_puente/q_out.txt','w').write('estado=%s heads=%s fuente=%s puesto=%s boom=%s ten=%s'%([round(c.eval(),2) for c in e.chans()],len(S.get('heads',[])),op(R+'/controles').par.Fuente.eval(),S['puesto'],S['boom'],S['ten']))
