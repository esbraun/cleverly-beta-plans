"""Reads the three seeds of search.py together: counts by rule, by correlation and by the size of the smaller arm."""
import pandas as pd,numpy as np
D=pd.concat([pd.read_csv(f"/tmp/x352/search-{s}.csv") for s in(1,2,3)]);A=D[D.kind!="static"].copy()
R="wald waldh skew skew2h skewh fieh wald_or waldh_or skewh_or".split()
def show(nm,E): print(nm,len(E),"laws |"," | ".join("%s %d, %.3f"%(s,(E[s]<.93).sum(),E[s].min()) for s in R))
print("laws under .93 and the lowest coverage, by rule");show("policy pairs",A);show("r at most .3",A[A.r<=.3]);show("smaller arm over 200 rows",A[A.small>200]);show("one treatment chance",A[A.tied]);show("a chance per stratum",A[~A.tied]);show("static arms",D[D.kind=="static"])
print("policy pairs: length over today median %.3f, 95%% point %.2f; rejects a ratio of 1: today %.3f, chosen %.3f; largest share of samples with a curve of 0: %.3f"%(A.len.median(),A.len.quantile(.95),A.rejW.mean(),A.rejS.mean(),A.zero.max()))
E=A[A.r<=.3];print("differences with r at most .3 (for X334): MOVER under .93 at %d of %d, lowest %.3f; skew-widened t with the added variance %d, lowest %.3f"%((E.mover<.93).sum(),len(E),E.mover.min(),(E.difh<.93).sum(),E.difh.min()))
F=A[A.skewh<.93].sort_values("skewh");print(F.kind.value_counts().to_dict());print(F["kind n small w g q odds r const wald skewh fieh difh".split()].round(3).to_string(index=False))
