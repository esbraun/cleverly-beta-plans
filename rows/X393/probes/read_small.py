"""Usage: read_small.py <dir>"""
import sys,json,glob
import numpy as np
from scipy.integrate import quad
from scipy.special import expit
R=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/'+(sys.argv[2] if len(sys.argv)>2 else 'small')+'-*')) for l in open(f)]
s=np.sqrt(1.16); I=lambda b:quad(lambda w:np.exp(-w*w/2/s/s)/s/np.sqrt(2*np.pi)*(expit(b+.5+.5*w)-expit(b+.5*w)),-12,12)[0]
M=lambda b:quad(lambda w:np.exp(-w*w/2/s/s)/s/np.sqrt(2*np.pi)*expit(b+.5*w),-12,12)[0]
T=dict(A=I(-.2),B=I(-.2),C=I(-3.),C2=I(-4.5))
def truth(law,k):
    if law=='E': return I(-.2) if 'one vs zero' in k else M(-.2) if 'zero]' in k else M(.3)
    return T[law] if law!='D' else .32 if 'zero]' in k and 'ey' in k else .05 if 'ey' in k else (-.27 if 'one vs zero' in k else .27)
base={(r['law'],r['seed'],k):v for r in R if r['set']=='default' and 'est' in r for k,v in r['est'].items()}
sets={}
for r in R: sets.setdefault((r['law'],r['set']),[]).append(r)
tot=bad=x369=0
for (law,st),rows in sets.items():
    ok=[r for r in rows if 'est' in r]; print(law,st,'fits',len(ok),'errors',len(rows)-len(ok),'full open',sum(r['full'][0] for r in ok),'refits open %.3f'%np.mean([r['open']/max(r['n'],1) for r in ok]))
    for k in sorted({k for r in ok for k in r['est']}):
        t=truth(law,k); m=np.mean([r['est'][k][0] for r in ok]); sh=[r for r in ok if r['est'][k][1] is not None]
        for name,g in(('taken',[r for r in sh if r['open']]),('  full solved',[r for r in sh if r['open'] and not r['full'][0]]),('  full open',[r for r in sh if r['open'] and r['full'][0]]),('kept',[r for r in sh if not r['open']])):
            if not g: continue
            e=[r['est'][k] for r in g]; ratio=np.sqrt(np.mean([a[1]**2 for a in e])/np.mean([(a[0]-m)**2 for a in e])); cov=np.mean([a[2][0]<=t<=a[2][1] for a in e])
            b=[base[law,r['seed'],k] for r in g if (law,r['seed'],k) in base]; b=[x for x in b if x[1] is not None]; bc=np.mean([x[2][0]<=t<=x[2][1] for x in b]) if b else np.nan
            un=ratio<.9 or cov<bc-.03; j=len(g)>=40
            if name=='taken': tot+=len(g)*j; bad+=len(g)*(j and un)
            print(f'   {k:28s} {name:13s} {len(g):4d} (full open {sum(r["full"][0] for r in g)}, X369 item {sum(r["flag"]>0 for r in g)}) RMS SE/dev {ratio:.3f} cover {cov:.3f} default {bc:.3f}','UNSOUND' if un and j else '' if j else 'not judged')
print('taken and judged',tot,'of them in unsound groups',bad)
