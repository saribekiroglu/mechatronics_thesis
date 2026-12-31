"""Bambu Studio profillerini duzlestirir (A1 0.4, Generic PETG). python3 dilimle.py <BBL_profil_klasoru> <cikti>"""
import json,sys,glob
B,O=sys.argv[1:3]
idx={}; ad={}
for f in glob.glob(B+'/**/*.json',recursive=True):
    try: d=json.load(open(f)); idx[(d.get('type'),d['name'])]=d; ad[d['name']]=d
    except Exception: pass
def flat(t,n):
    d=idx.get((t,n)) or ad[n]; r={}
    if d.get('inherits'): r=flat(t,d['inherits'])
    for i in d.get('include',[]): r.update({k:v for k,v in flat(t,i).items() if k not in('name','type')})
    r.update(d); r.pop('include',None); return r
def w(n,d): d['from']='system'; json.dump(d,open(f'{O}/{n}.json','w'),ensure_ascii=False,indent=1)
w('makine',flat('machine','Bambu Lab A1 0.4 nozzle')); w('petg',flat('filament','Generic PETG @BBL A1'))
w('standart',flat('process','0.20mm Standard @BBL A1'))
p=flat('process','0.20mm Strength @BBL A1'); w('guclu',p)
