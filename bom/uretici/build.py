import sys,os,glob,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geo
from core import PARTS
R=sys.argv[1]+'/'   # 3B çizimin project klasörü
for f in glob.glob(R+'*.part.txt'): os.remove(f)
A=['partdown 3','assembly "GES temizleme robotu Rev5" {']
for p in PARTS:
    open(R+p.id+'.part.txt','w').write(p.text()); A.append(f'  use {p.id} = part("{p.id}.part")')
A.append('  frame w = place(origin: [0, 0, 0], z: [0, 0, 1])')
A.append('  frame firca = place(origin: [0, -235 mm, 45 mm], z: [1, 0, 0])')
A.append('  // Fırça mili kollardaki rulmanlarda döner')
A.append('  joint firca_donus = revolute(firca, f05.o, same_way: true, at: 0 deg)')
A.append('  frame fmil = place(origin: [0, 0, 0], z: [0, 0, 1])')
for p in PARTS:
    if p.id=='f05': continue
    if p.rev: A.append(f'  joint j_{p.id} = fixed(f05.o, {p.id}.o, same_way: true)')
    else: A.append(f'  joint j_{p.id} = fixed(w, {p.id}.o, same_way: true)')
A=[a for a in A if 'fmil' not in a]
A.append('}')
open(R+'main.asm.txt','w').write('\n'.join(A)+'\n')
json.dump({"title":"Nozullar kelepçeli gövdeye geçti","reason":"Ø10 boruya nozul dişi açılamıyor."},open(R+'change.json','w'),ensure_ascii=False)
print(len(PARTS),'parca', sum(p.adet for p in PARTS),'adet')
