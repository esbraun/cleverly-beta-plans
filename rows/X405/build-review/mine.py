"""Own check of the whole summary path: simulate rows with losses and withheld draws, compare verdicts with an independent rule."""
import numpy as np, pandas as pd, sys
from scipy.stats import beta
from tests.studies import learned_rule_optimal_regret_properties as r, learned_rule_fold_covariance_properties as f
from tests.studies.evidence import property_failures as pf
def C(h,n): return (beta.ppf(.005,h,n-h+1) if h else 0., beta.ppf(.995,h+1,n-h) if h<n else 1.)
rng=np.random.default_rng(int(sys.argv[1])); bad=n=pas=0; T={}
for t in range(4000):
    control=rng.random()<.5; M=int(rng.integers(300,9000)); W=int(M*rng.choice([0,.005,.02,.05,1.],p=[.25,.25,.25,.24,.01])); L=int(rng.integers(0,int(.01*M)+1)); S=M-W
    q=rng.normal(.915 if control else rng.choice([.93,.975]),.01); H=min(S,int(S*q)); s=C(H,S) if S else (np.nan,np.nan); d=C(H,M)
    mod,fam=(r,r.study.NECESSITY if control else r.study.COVERAGE) if rng.random()<.5 else (f,f.study.NECESSITY if control else f.study.SETTLED)
    cell=mod.study.PROPERTY_CELLS[fam][0]
    row=pd.Series(dict(property=fam,cell=cell,role="control" if control else "positive",replicates=M,failed_replicates=L,coverage=H/M,coverage_ci_lower=d[0],coverage_ci_upper=d[1],withheld_count=W,shown_replicates=S,shown_coverage=H/S if S else np.nan,shown_ci_lower=s[0],shown_ci_upper=s[1],shown_se_ratio=np.nan,se_ratio_ci_lower=1.,se_ratio_ci_upper=1.))
    a=mod.row_passes(*((fam,cell) if mod is f else (fam,)),row)
    c=next(x.clauses[0] for x in mod.PROPERTY_RULES if fam in x.families); ctx=pf.Context(mod.STUDY,pd.DataFrame(),row.to_frame().T)
    worst=all(j.passed for _,j in c.candidates(ctx,row)) and c.read(ctx,row).passed
    N=M+L
    want_a=bool(S) and (s[1]<.92 if control else d[0]>=.92 and s[1]<=.98)
    want_w=want_a and (C(H+L,S+L)[1]<.92 if control else C(H,N)[0]>=.92 and C(H+L,S+L)[1]<=.98)
    bad+=a!=want_a or worst!=want_w; n+=1; pas+=worst; k=(control,want_a,want_w); T[k]=T.get(k,0)+1
print(n,"cases, disagreements",bad,"passed",pas,T)
