"""X151-F5 confirmation item 4: the SE ratio r = mean(se)/sd(psi) on real replicates. Reads the per-replicate
CSV of `uncl_att.py` (iid_mix6 unclustered, R = 2000, cleverly-tmle cd198b3d) and compares the bootstrap sd of r
(4000 resamples) and its influence-function equivalent with the 0.75/sqrt(n) that rev 3 assumed. No fits.
Usage: python se_sd_check.py [CSV]
"""
import os, sys
import numpy as np, pandas as pd
d=pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "uncl_att.csv.gz"))
rng=np.random.default_rng(1)
for e,g in d.groupby("est"):
    p=g.psi.values; s=g.se.values; n=len(p)
    r=s.mean()/p.std(ddof=1)
    bs=[]
    for _ in range(4000):
        i=rng.integers(0,n,n); bs.append(s[i].mean()/p[i].std(ddof=1))
    bs=np.array(bs)
    z=(p-p.mean())/p.std(); k=(z**4).mean()
    IF=r*((s-s.mean())/s.mean()-((p-p.mean())**2-p.var())/(2*p.var()))
    print(e,n,f"r {r:.3f} boot sd*sqrt(n) {bs.std()*np.sqrt(n):.3f} IF {IF.std():.3f} kurt {k:.2f} cv(se) {s.std()/s.mean():.3f} corr(se,|z|) {np.corrcoef(s,abs(z))[0,1]:.2f}")
