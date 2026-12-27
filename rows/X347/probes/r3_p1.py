import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
from cleverly.interventions import ModifiedPolicy
W=np.where
P=ModifiedPolicy("toW",apply=lambda a,h: np.asarray(h["W"],float),policy_kind="known")
g=np.random.default_rng(3); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def D(c): return pd.DataFrame(dict(W=w,A=a,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
go("mtp0",D(panel(g,n,[W(f,0.,.2)])),{"toW":P,"rule":rule},"rule",[1],["Y1"])
go("mtp1",D(panel(g,n,[W(f,1.,.2)])),{"toW":P,"rule":rule},"rule",[1],["Y1"])
