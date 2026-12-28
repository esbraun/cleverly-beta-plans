"""IPSI studies: the smallest number of rows, of any treatment history that is possible at its last visit, over 40 samples at the primary size (10 where n is 80,000 or more). No fits."""
import warnings; warnings.filterwarnings("ignore")
import re, itertools, pandas as pd
from tests.studies import canonical_ipsi_repeated as a, canonical_categorical_incremental as b, canonical_longitudinal_incremental as c, canonical_longitudinal_incremental_dropout as d, refuter_calibration_longitudinal as e
def low(f):
    f=pd.DataFrame(f); A=sorted([x for x in f if re.fullmatch(r"A_?\d+",x)]); m=1e9
    for k in range(1,len(A)+1):
        g=f[A[:k]].dropna(); lv=[sorted(g[x].unique()) for x in A[:k]]; n=g.value_counts(); m=min(m,min(int(n.get(t,0)) for t in itertools.product(*lv)))
    return A,m
for mod,ns in ((a,None),(b,None),(c,None),(d,None),(e,None)):
    S=[s for s in (mod.STUDY.scenarios if hasattr(mod.STUDY,"scenarios") else mod.SCENARIOS)]
    n=mod.PRIMARY_N
    for s in S:
        try: R=[low(mod.draw_from_seed(s,n,i)[0]) for i in range(10 if n>=80000 else 40)]
        except Exception as x: print(mod.__name__[14:],s,type(x).__name__,str(x)[:80]); continue
        print(mod.__name__[14:],s,"n",n,R[0][0],"smallest history",min(r[1] for r in R),flush=True)
