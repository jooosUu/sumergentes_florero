R='/project1/florero_pantalla'
S=mod(R+'/logica').S
open('C:/td_puente/q_out.txt','w').write('puesto=%s area=%s'%(S['puesto'],S.get('area_est')))
