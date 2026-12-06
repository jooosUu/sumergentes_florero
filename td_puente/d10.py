R='/project1/florero_pantalla'
S=mod(R+'/logica').S
kj=op(R+'/teclado_j')
open('C:/td_puente/q_out.txt','w').write('manual=%s sim=%s puesto=%s boom=%.1f ten=%.2f n=%s keyJ=%s chans=%s'%(S.get('manual'),S['sim_puesto'],S['puesto'],S['boom'],S['ten'],S.get('n'),[c.eval() for c in kj.chans()],kj.numChans))
