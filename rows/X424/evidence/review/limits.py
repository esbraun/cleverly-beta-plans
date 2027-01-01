# Usage: limits.py LAW[,LAW] R [cf|shrunk]. The library PAF limits against targeted.py (run on 12affa5e and 1896c2c5).
import sys,os; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"independent-plan-review")); a=sys.argv[1:]
import targeted as T, pandas as pd, numpy as np
for nm in a[0].split(","):
    d=pd.DataFrame([T.one((nm,i,0,a[2] if len(a)>2 else "")) for i in range(700,700+int(a[1]))])
    if "err" in d: print(nm,"err",d.err.dropna().iloc[:1].tolist()); d=d[d.err.isna()]
    q=d.main_len/d.targ_len-1
    print(nm,a[2:],len(d),"max rel diff %.1e"%abs(q).max(),"init differs",int((abs(d.init_len/d.main_len-1)>1e-6).sum()),"cover",d.main.sum(),d.targ.sum(),"pole",d.pole.sum(),"gap %.1e"%d.gap.max(),flush=True)
