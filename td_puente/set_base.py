op('/project1/florero_arbol/controles').par.Basevacio = 0.03
op('/project1/florero_arbol/controles').par.Sensibilidad = 2.2
op('/project1/florero_arbol/controles').par.Velocidad = 2.4
project.save()
open('C:/td_puente/set_base_ok.txt', 'w').write('OK BASE 0.03')
