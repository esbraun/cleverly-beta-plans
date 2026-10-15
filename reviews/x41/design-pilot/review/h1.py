import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
from tests.studies import sequential_baselines_properties as p

def closed(f):
    n=len(f); psi=0.0; ic=np.zeros(n)
    x=f.W.values*2+f.L1.values
    fol=(f.A1.values==1)&(f.C1.values==1)
    y=np.nan_to_num(f.Y1.values)
    Q=np.zeros(n)
    for c in range(4):
        m=x==c; fm=m&fol
        q=y[fm].mean(); Q[m]=q
        ic+= np.where(fm,(y-q)/ (fm.sum()/m.sum()),0.0)
    psi=Q.mean(); ic+=Q-psi
    return psi, np.sqrt(np.mean(ic**2)/n)

for r in range(3):
    f=laws.D2S.sample(2000, 1000+r)
    res=s.fit("ice","D2S",f)
    e=res["risk_regimen[static_12 @ t=1]"]
    print(e.psi, e.std_error, closed(f))
# Monte Carlo of the closed form via the sampler (cheap)
truth=laws.D2S.truth(laws.D2_PLANS["static_12"],horizon=1)
pts,mass=laws.D2S.support; rows=laws.D2S._rows(); cols=laws.D2S.columns()
rng=np.random.default_rng(7)
est=[];se=[]
for r in range(20000):
    cells=rng.choice(len(mass),size=2000,p=mass)
    f=pd.DataFrame(rows[cells],columns=cols)
    a,b=closed(f); est.append(a); se.append(b)
est=np.array(est); se=np.array(se)
print("R=20000 ratio", se.mean()/est.std(ddof=1), "cov", np.mean(np.abs(est-truth)<=1.96*se), "bias/sd",(est.mean()-truth)/est.std())
