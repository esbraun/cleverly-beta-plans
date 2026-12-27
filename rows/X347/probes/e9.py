from e import *
from cleverly.interventions import Stochastic
import inspect
print(inspect.signature(Stochastic.__init__))
g=np.random.default_rng(11); n=1500; w=g.integers(0,3,n); a=g.integers(0,3,n)
def D(c,**k): return pd.DataFrame(dict(W=w,A=a,**k,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(c.shape[1])}))
# stochastic: random between level W and level (W+1)%3 : followers a in {w,w+1}
def pr(h):
    ww=np.asarray(h["W"]).astype(int); p=np.zeros((len(ww),3)); p[np.arange(len(ww)),ww]=.5; p[np.arange(len(ww)),(ww+1)%3]=.5; return p
f=(a==w)|(a==(w+1)%3)
try:
    S=DynamicRegimen("st",(Stochastic(pr,"st",density_kind="known"),),rule_kind="known")
except Exception as e: print(repr(e)); S=None
if S:
    c=panel(g,n,[np.where(f,0,.2),np.where(f,.0,.2)]); go("stoch0",D(c),{"st":S,"ctl":0},"ctl",[2],["Y1","Y2"])
    c=panel(g,n,[np.where(f,.3,.2),np.where(f,1.,.2)]); go("stoch1",D(c),{"st":S,"ctl":0},"ctl",[2],["Y1","Y2"])
