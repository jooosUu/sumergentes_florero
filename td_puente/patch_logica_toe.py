import struct, subprocess, shutil, os, sys
sys.path.insert(0,'C:/td_puente')
import parche_congela
BASE='G:/Otros ordenadores/Mi portátil/RESPALDO_PC/02_TouchDesigner/obra_de_arte_touchdesigner/presentacion/'
EXP='C:/td_puente/exp/'
os.chdir(EXP)
for n in ('pan.toe','pan.toe.dir','pan.toe.toc'):
	if os.path.isdir(n): shutil.rmtree(n)
	elif os.path.exists(n): os.remove(n)
shutil.copy(BASE+'florero_pantalla.toe','pan.toe')
subprocess.run(['C:/Program Files/Derivative/TouchDesigner/bin/toeexpand.exe','pan.toe'],capture_output=True)
DIR=EXP+'pan.toe.dir/project1/florero_pantalla/'
p=DIR+'logica.text'
b=open(p,'rb').read()
assert b[:3]==b'2\n*'
cab=bytearray(b[:27]); t=b[27:].decode('utf-8')
for m in (parche_congela,): t=m.parchar(t)
tb=t.encode('utf-8'); cab[23:27]=struct.pack('>I',len(tb))
open(p,'wb').write(bytes(cab)+tb)
shutil.copy(BASE+'florero_pantalla.toe','pan_original2.toe')
os.remove('pan.toe')
subprocess.run(['C:/Program Files/Derivative/TouchDesigner/bin/toecollapse.exe','pan.toe'],capture_output=True)
assert os.path.exists('pan.toe')
shutil.copy('pan.toe',BASE+'florero_pantalla.toe')
print('ok',os.path.getsize(BASE+'florero_pantalla.toe'))
