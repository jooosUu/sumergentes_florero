R='/project1/florero_pantalla'
o=op(R+'/kin_depth')
out='%s active=%s %sx%s\n'%(o.type,o.par.active.eval(),o.width,o.height)
out+=', '.join('%s=%s'%(p.name,p.eval()) for p in o.pars())
o.save('C:/td_puente/kd.png')
open('C:/td_puente/q_out.txt','w').write(out)
