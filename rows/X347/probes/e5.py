from e import *
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
g=np.random.default_rng(5); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
def D(c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
c=panel(g,n,[np.full(n,.3),np.where(f,1,.2)]); R={"rule":rule,"ctl":0}
print("## neighbour beside limit 1"); go("with",D(c),R,"ctl",[2],["Y1","Y2"],("drop",)); go("alone",D(c),{"ctl":0},"ctl",[2],["Y1","Y2"],("off",))
print("## no follower left at node 2 (all fail at 1), horizon 1 and 2")
c=panel(g,n,[np.where(f,1,.2),np.full(n,.2)]); 
go("h1",D(c),R,"ctl",[1],["Y1","Y2"]); go("h12",D(c),R,"ctl",[1,2],["Y1","Y2"])
print("## stochastic")
from cleverly.longitudinal import StochasticRegimen
import inspect; print(inspect.signature(StochasticRegimen))
