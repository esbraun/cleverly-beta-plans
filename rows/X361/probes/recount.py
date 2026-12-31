"""Run beside the first receipts with the repository import path."""
import csv
from pathlib import Path
import statistics as st

def rows(tag):
    with open(tag+'.csv') as h:
        return list(csv.DictReader(h))

with open('counts.txt','w',newline='\n') as out:
    def log(*args):
        print(*args,file=out,flush=True)
    x=rows('main')
    assert len(x)==400
    for k in ['tree','cubic']:
        v=[r for r in x if r['k']==k]
        log(k,len(v),sum(int(r['hit']) for r in v),st.mean(float(r['se']) for r in v)/st.stdev(float(r['psi']) for r in v),sum(int(r['pass']) for r in v),v[0],set((r['label'],r['warnings']) for r in v))
    for name in ['known','estimated','residual']:
        for k in sorted(set(r['k'] for r in rows(name))):
            v=[r for r in rows(name) if r['target']=='ate' and r['k']==k]
            a=[r for r in v if r['label']=='supported']
            log(name,k,len(v),len(a),sum(float(r['hit']) for r in a),sum(float(r['score']) for r in a),v[0])
    for name in ['pricetwo','priceD06','priceL','known-binary-50100']:
        for form in ['Qg','plain','oracle']:
            v=[r for r in rows(name) if r['form']==form]
            if v: log(name,form,len(v),st.mean(float(r['width']) for r in v),sum(int(r['hitd']) for r in v))
    # Omitted tables. Recompute gains from the archived readings at printed resolution.
    lines=Path('readings.txt').read_text().splitlines()
    old=float(next(l for l in lines if l.startswith('r100 ate 3000')).split()[3])
    i=lines.index('known-binary-70000.csv')
    for l in lines[i+2:i+10]:
        if l.split()[1] in ('oracle','plain'):
            log(l,'gain',round(float(l.split()[6])-old,4),'need',round(.92-old,4))
