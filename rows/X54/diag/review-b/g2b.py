import numpy as np, pandas as pd
from scipy import stats
d=pd.read_csv('/home/user/x54-b/tests/canonical/boundary_node_ltmle/pilot.csv.gz',keep_default_na=False)
rng=np.random.default_rng(3)
def student(e):
    m=e.mean(); s=e.std(ddof=1); h=stats.t.ppf(0.995,len(e)-1)*s/np.sqrt(len(e)); return m-h,m+h
for cell,a,b in [('interior_n200_crossfit',7,395),('interior_n100',3,399)]:
  for tg in ['always','never','contrast']:
    g=d[(d.cell==cell)&(d.target==tg)&(d.lost=='')]
    e=(pd.to_numeric(g.psi)-pd.to_numeric(g.truth)).to_numpy(float)
    ok=0;S=1000;kmin=None
    for s in range(S):
        k=rng.binomial(4000,rng.beta(a,b)); x=rng.choice(e,4000-k); m=0.25*x.std(ddof=1)
        good=True
        for j in (0,k):
            y=np.concatenate([x,np.full(j,x.min()),np.full(k-j,x.max())]); lo,hi=student(y)
            if not(-m<=lo and hi<=m): good=False
        ok+=good
    # deterministic: smallest k that fails at pilot values replicated
    x=np.tile(e,10)
    for k in range(0,400):
        m=0.25*x.std(ddof=1); bad=False
        for j in (0,k):
            y=np.concatenate([x,np.full(j,x.min()),np.full(k-j,x.max())]); lo,hi=student(y)
            if not(-m<=lo and hi<=m): bad=True
        if bad: kmin=k;break
    print(cell,tg,'pass predictive',ok/S,'smallest failing k at pilot values',kmin)
