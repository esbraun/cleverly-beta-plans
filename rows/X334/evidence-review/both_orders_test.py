"""Test of both_orders.patch: apply it to evidence/hidden_variance.py first. Without it the first line fails."""
from pathlib import Path
import sys;sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"evidence"))
import numpy as np
from hidden_variance import group_reach
n=6000;m=np.repeat([1.,.2,0],[600,500,4900]);g=np.repeat([.04,.004,.5],[600,500,4900]);y=np.full(n,np.nan);y[:24]=0;y[600:602]=[0,1];Q=np.full(n,.04);b=np.maximum(g,.05)
R=group_reach(m,b,y,n,Q=Q,free=g);print("report's example: reach %.8f"%R);assert abs(R-(1-.025**(1/24))*600/n)<1e-12
rng=np.random.default_rng(0)
for _ in range(2000):
    k=rng.integers(20,200);m=rng.choice([.1,.5,1.],k);g=rng.choice([.004,.02,.1,.4],k);b=np.maximum(g,.05);y=np.where(rng.random(k)<.3,(rng.random(k)<.1)*1.,np.nan);Q=rng.choice([.1,.2],k)
    both,tied,order=group_reach(m,b,y,k,Q=Q,free=g),group_reach(m,b,y,k,Q=Q),group_reach(m,g,y,k,Q=Q);assert both==max(tied,order)
    b=np.maximum(g,.001);assert group_reach(m,b,y,k,Q=Q,free=g)==group_reach(m,b,y,k,Q=Q)
print("2,000 random groups: the larger of the two reaches, and unchanged where no chance is under the bound")
