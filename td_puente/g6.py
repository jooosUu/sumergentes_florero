R='/project1/florero_pantalla'
k=op(R+'/kinect')
ch=[(c.name,round(c.eval(),2)) for c in k.chans()]
S=mod(R+'/logica').S
open('C:/td_puente/q_out.txt','w').write('active=%s nchans=%s\n%s\nS keys n=%s en=%s nsim=%s'%(k.par.active.eval(),len(ch),ch[:12],S['n'],S['en'],S['nsim']))
