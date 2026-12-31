import csv,io,sys
from pathlib import Path
from collections import Counter
sys.path[:0]=[sys.argv[1]+'/src',sys.argv[1]]
import cleverly._inference_status as S, cleverly._longitudinal_floors as F
print(S.__file__)
def show(p): return list(csv.DictReader(io.StringIO((Path(__file__).parents[2]/'probes/rev4'/p).read_text())))
E=show('entries.csv')
def des(n):
    a,b,c,d=n.split('_'); return (int(a[1:]),int(b[1:]),c,d)
eff={}
for (f,d,k),v in S.LONGITUDINAL_ESTIMAND_FLOORS.items():
    eff[f,(d.nodes if hasattr(d,'nodes') else tuple(d.__dict__.values())[0],)+tuple(d.__dict__.values())[1:],k]=v
un={(f,tuple(d.__dict__.values()),k) for f,d,k in S.UNMEASURED_LONGITUDINAL_ENTRIES}
print(len(E),len(F.UNMEASURED_ENTRIES),len(un),len(eff))
c=Counter();odd=[]
for r in E:
    key=(r['family'],des(r['design']),r['kind']); v=eff.get(key)
    g='msm' if r['kind'].startswith('msm') else 'mean'
    st='unm' if key in un else ('40' if v==40 else 'below')
    c[g,st,r['queued']]+=1
    if st!='unm': odd.append((r['family'][6:],r['design'],r['kind'],r['shipped'],v,r['queued']))
for k,v in sorted(c.items()):print(k,v)
for o in odd: 
    if o[2][:3]!='msm' or o[5]=='1':print(o)
order=show('order.csv'); q={(r['study'],r['design']) for r in order if r['selected']=='1'}
print(sorted(q))
need=set()
for r in E:
    if r['queued']=='1' and r['kind'].startswith('msm'):
        k=(r['family'],des(r['design']))
        st=sorted(x[2] for x in F.UNMEASURED_ENTRIES if x[:2]==k and not x[2].startswith(('rule','stoch')))
        print(r['family'][6:],r['design'],r['kind'],'old',r['shipped'],'now',eff[k[0],k[1],r['kind']],'static-unmeasured',st,'designs-run queued',('designs',r['design']) in q)
        if ('designs',r['design']) not in q: need.add(r['design'])
print(sorted(need))
for r in order:
    if r['study']=='designs' and r['design'] in need: print(r['rank'],r['design'],r['total'])
print('---- 8.1 checks')
means={k for k in F.UNMEASURED_ENTRIES}|{(f,d,k) for (f,d),ks in F.MEASURED_KINDS.items() for k in ks}
sh={(r['family'],des(r['design']),r['kind']) for r in E if not r['kind'].startswith('msm')}
print('eligible',len(means),'shared',len(sh),'shared within eligible',len(sh&means),'rule/stochastic on categorical left out',[k for k in means-sh if k[2].startswith(('rule','stoch')) and k[1] not in F.SHIFT_BOUNDS])
print('static or continuous rest',len(means-sh),Counter(k[1] in F.SHIFT_BOUNDS for k in means-sh))
bad=[];
for (f,d,k),v in eff.items():
    if k=='msm_identity':
        m=max([w for (a,b,c),w in eff.items() if (a,b)==(f,d) and not c.startswith('msm')] or [0])
        if v<m: bad.append((f,d,v,m))
print('identity below a mean',bad)
qd={d for s,d in q if s=='designs'}
st=[(k[0][6:],k[1],k[2]) for k in F.UNMEASURED_ENTRIES if k not in sh and k[1] in {des(x) for x in qd}]
print('static entries at 40 in the nine queued designs',len(st),'of',len(F.UNMEASURED_ENTRIES-sh))
import cleverly
print(S.POINT_ESTIMAND_FLOORS.__class__, sum(v<40 for (f,d,k),v in eff.items() if k.startswith('msm')),'msm entries below 40 now')
