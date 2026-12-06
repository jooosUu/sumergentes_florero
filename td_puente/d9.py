R='/project1/florero_pantalla'
S=mod(R+'/logica').S
open('C:/td_puente/q_out.txt','w').write('manual=%s sim=%s puesto=%s boom=%.1f rep=%.2f ten=%.2f'%(S.get('manual'),S['sim_puesto'],S['puesto'],S['boom'],S['rep'],S['ten']))
S['sim_puesto']=True
