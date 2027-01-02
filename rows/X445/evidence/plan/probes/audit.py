import ast,csv,re
from pathlib import Path
from tests.studies.evidence.registry import registered
reg=registered()
print(len(reg),sum(s.seed==1844529787 for s in reg))
for tab,key in [('summary','estimand'),('properties','cell')]:
    files=total=0
    hits=[]
    for s in reg:
        path=s.artifacts/(tab+'.csv')
        if not path.exists(): continue
        files+=1
        for r in csv.DictReader(path.open()):
            total+=1
            if re.search(r'contrast\(|hand_contrast|custom_contrast|smooth_contrast',r[key],re.I):
                hits.append((s.slug,r[key]))
    print(tab,files,total,len(hits),sorted(set(hits))[:15])
for p in sorted(Path('tests/studies').rglob('*.py')):
    for t in ast.walk(ast.parse(p.read_text())):
        if isinstance(t,ast.Call) and (getattr(t.func,'attr','')=='contrast' or getattr(t.func,'id','')=='smooth_contrast'):
            print(p.stem,t.lineno,ast.unparse(t.func))
from scipy.stats import binom
for n in range(1000,5001,100):
    k=int(binom.ppf(.995,n,.92))+1
    miss=binom.cdf(k-1,n,.95)
    if 9*miss<=.05:
        print(n,k,1-miss,1-9*miss,binom.cdf(k-1,n,.90),binom.sf(k-1,n,.92))
        break
