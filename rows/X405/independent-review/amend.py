"""Check rev 2's numbers independently, and recount the raw masks and hits that its author lacked. argv: tmle root, rows/X405"""
import sys
import pandas as pd, pyarrow.dataset as ds, numpy as np
from scipy.stats import beta
def C(h,n):
    return (beta.ppf(.005,h,n-h+1) if h else 0., beta.ppf(.995,h+1,n-h) if h<n else 1.)
p=lambda *a:print(*a)
for h,n in [(7297,8000),(7137,7840),(7807,8000),(7647,7840),(7268,8000),(7268,7840),(27400,30000),(27400,29760),(7801,8000),(7801,7920)]: p(h,n,"%.6f %.6f"%C(h,n))
p("loss control complete %.6f j=8 %.6f wrong denominator %.6f"%(C(7281,7984)[1],C(7289,7992)[1],C(7289,8000)[1]))
p("loss floor complete %.6f j=0 %.6f"%(C(7415,7992)[0],C(7415,8000)[0]))
# brute force: lost draws may be shown hits, shown misses or withheld; is the plan's binding end the worst of all?
rng=np.random.default_rng(405); bad=0
for _ in range(300):
    S=int(rng.integers(1,400));H=int(rng.integers(0,S+1));W=int(rng.integers(0,40));L=int(rng.integers(0,8));N=S+W+L
    lo=min(C(H+a,N)[0] for a in range(L+1)); hi=max(C(H+a,S+a+b)[1] for a in range(L+1) for b in range(L-a+1))
    bad+=abs(lo-C(H,N)[0])>1e-12 or abs(hi-C(H+L,S+L)[1])>1e-12
p("binding ends differ from brute force:",bad,"of 300")
e=np.r_[np.tile([-1,1],950),np.full(100,8.)]; p("ratio all %.6f kept %.6f"%(1/e.std(ddof=1),1/e[:1900].std(ddof=1)))
root,row=sys.argv[1:]; a=pd.read_csv(row+"/probes/attacks.csv").fillna("")
t=ds.dataset(root+"/tests/canonical/learned_rule_fold_covariance/property-replicates.parquet"); j=pd.read_csv(row+"/probes/projection.csv"); j=j[j["mask"]=="per-tag"]
for r in j.itertuples():
    s,tag=r.cell.split("__"); n=2300 if "500" in s else 600
    x=t.to_table(columns=["replicate","covered"],filter=(ds.field("cell")==r.cell)).to_pandas()
    held={int(k.i) for k in a.itertuples() if k.setting==s and tag in k.held.split()}
    g=x[x.replicate<n]; h=g.replicate.isin(held); R=len(x)
    lost=round(R*int(g.covered[h].sum())/n)
    p(r.cell,"held",int(h.sum()),"hits lost",int(g.covered[h].sum()),"| full",R,int(x.covered.sum()),"->%.6f lower %.6f"%((x.covered.sum()-lost)/R,C(x.covered.sum()-lost,R)[0]),"plan",r.old,r.all,r.all_lo)
