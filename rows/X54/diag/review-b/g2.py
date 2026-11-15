import numpy as np, pandas as pd
from scipy import stats
import sys
sys.path.insert(0,'/home/user/x54-b')
from tests.studies import boundary_node_ltmle as study
from tests.studies import boundary_node_properties as props
d=pd.read_csv('/home/user/x54-b/tests/canonical/boundary_node_ltmle/pilot.csv.gz',keep_default_na=False)
loss={c.name:(d[(d.cell==c.name)&(d.lost!='')].shape[0]/3)/400 for c in study.CELLS}
R=4000; rng=np.random.default_rng(1); S=400
t99=stats.t.ppf(0.995,R-1)
def student(e):
    m=e.mean(); s=e.std(ddof=1); h=stats.t.ppf(0.995,len(e)-1)*s/np.sqrt(len(e)); return m-h,m+h
out=[]
for c in study.CELLS:
  for tg in study.TARGETS:
    g=d[(d.cell==c.name)&(d.target==tg)&(d.lost=='')]
    e=(pd.to_numeric(g.psi)-pd.to_numeric(g.truth)).to_numpy(dtype=float)
    sb=e.mean()/e.std(ddof=1)
    p=loss[c.name]
    pc=pw=0
    for s in range(S):
        k=rng.binomial(R,p) if p>0 else 0
        x=rng.choice(e,R-k)
        sd=x.std(ddof=1); m=0.25*sd
        lo,hi=student(x); okc= -m<=lo and hi<=m
        ok=okc
        if k and okc:
            for j in (0,k):  # extremes suffice for the worst case: convex/concave
                y=np.concatenate([x,np.full(j,x.min()),np.full(k-j,x.max())])
                lo,hi=student(y)
                if not(-m<=lo and hi<=m): ok=False;break
        pc+=okc; pw+=ok
    out.append((c.name,tg,round(sb,3),round(e.std(ddof=1),4),round(e.min(),3),round(e.max(),3),p,pc/S,pw/S))
df=pd.DataFrame(out,columns=['cell','target','std_bias','sd','emin','emax','loss','pass_cc','pass_wc'])
print(df.to_string())
print('family G2 (indep approx):',np.prod(df.pass_wc))
