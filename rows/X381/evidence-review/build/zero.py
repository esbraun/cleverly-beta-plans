import warnings,sys; warnings.simplefilter("ignore")
import numpy as np,pandas as pd, cleverly
from cleverly import effect_curves as ec
from tests.unit.test_score_silent_cells import assess
from tests.unit.test_replicate_weights import _jk1
print(cleverly.__file__)
if hasattr(ec,"_pair_lost"):
    s0=ec._pair_lost
    def spy(*a):
        r=s0(*a); print("    delta,tau",r); return r
    ec._pair_lost=spy
def go(tag,d,scale,**kw):
    try:
        r=assess(d,scale,**kw); e=[v for k,v in r.estimates.items() if "-" in k][0]
        print(f"{tag:34s}{scale:11s}{r.status:13s} rank {r.span['rank']}/{r.span['columns']} psi {e.psi:.6g} se {e.std_error} plug {e.plugin_std_error:.3g} inf {e.supplies_inference}")
    except Exception as x: print(f"{tag:34s}{scale:11s}{type(x).__name__}: {str(x)[:80]}")
def base(J,w=(-1.,1.)): return pd.DataFrame(dict(S=np.tile(np.repeat([0.,1.],4),J),W=np.tile(list(w),4*J),A=np.tile([0.,0.,1.,1.],2*J),psu=np.repeat(np.arange(J),8),Y=np.tile([1.,0.,0.,1.,0.,1.,1.,0.],J)))
d=base(80)
rich=pd.DataFrame(np.tile(np.random.default_rng(1).permutation(1),(1,1)))
r=np.random.default_rng(5); k=30
cell=dict(S=r.integers(0,2,k)*1.,W=r.normal(size=k),A=r.integers(0,2,k)*1.,Y=r.integers(0,2,k)*1.)
D=pd.DataFrame({a:np.tile(b,80) for a,b in cell.items()}); D["psu"]=np.repeat(np.arange(80),k)
for sc in("difference","log_ratio"):
    go("identical, Z=-S",d.assign(Z=-d.S),sc,cluster="psu")
    go("identical rich, Z=-S",D.assign(Z=-D.S),sc,cluster="psu")
    go("identical rich, Z=.3S+.1",D.assign(Z=.3*D.S+.1),sc,cluster="psu")
    go("identical rich, Z=S+1e-11W",D.assign(Z=D.S+1e-11*D.W),sc,cluster="psu")
    go("identical rich, Z=W (full rank)",D.assign(Z=D.W),sc,cluster="psu")
    n=len(d); g=np.arange(n)//8%40; R=pd.DataFrame(_jk1(g),columns=[f"r{j}" for j in range(40)])
    from cleverly import ReplicateDesign
    go("JK1 identical, Z=-S",pd.concat([d.assign(Z=-d.S,wt=1.),R],axis=1),sc,weights="wt",replicates=ReplicateDesign(tuple(R),"JK1"))
    go("no cluster",d.assign(Z=-d.S),sc)
