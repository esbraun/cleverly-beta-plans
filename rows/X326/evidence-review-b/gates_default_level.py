import sys,pandas as pd
from scipy.stats import beta
def cp(k,n,a=.01): return (beta.ppf(a/2,k,n-k+1) if k else 0., beta.ppf(1-a/2,k+1,n-k) if k<n else 1.)
for st in ("ovb_limit_plain","ovb_limit_default_level"):
    t=pd.read_csv(f"{sys.argv[1]}/tests/canonical/{st}/properties.csv"); t=t[t.role=="positive"]
    s=t[t.property=="default_level_coverage"].set_index("cell")
    for fam,lo,hi in (("default_level_coverage",.92,.98),("upper_level_coverage",.955,.995)):
        g=t[t.property==fam].set_index("cell"); n=(s.in_scope_share*s.in_scope_share_draws).round().reindex(g.index); k=(g.in_scope_coverage*n).round()
        c=pd.DataFrame([cp(int(a),int(b)) for a,b in zip(k,n)],index=g.index,columns=["lo","hi"])
        print(st,fam,"cells",len(g),"all-draw hi max",round(g.coverage_ci_upper.max(),5),"in-scope lo min",round(c.lo.min(),5),c.lo.idxmin(),"hi max",round(c.hi.max(),5),"pass",bool((c.lo>=lo).all() and (c.hi<=hi).all()), "share lo min", s.in_scope_share_ci_lower.min().round(4))
