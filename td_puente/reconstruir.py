CARPETA = 'c:/Users/juanj/Desktop/obra_de_arte_touchdesigner'
exec(open(CARPETA + '/scripts/construir_arbol.py', encoding='utf-8').read())
project.save(CARPETA + '/florero_arbol.toe')
open('C:/td_puente/q_res.txt', 'w', encoding='utf-8').write('RECONSTRUIDO Y GUARDADO OK')
