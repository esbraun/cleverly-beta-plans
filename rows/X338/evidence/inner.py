import sys,pandas as pd,numpy as np
for f in sys.argv[1:]:
    D=pd.read_parquet(f)
    for k,g in D.groupby("k",sort=False):
        t=g.psii.mean(); c=lambda q:f"{((q.loi<=t)&(q.hii>=t)).mean():.3f}({len(q)})"; tb=g.psi0.mean(); w=g.R<.95; wi=g.Ricell<.95
        print(f,k,"inner own-mean coverage",c(g),"SE/SD %.2f"%(np.sqrt((g.sei**2).mean())/g.psii.std()),"cells-only R %.3f withheld %.3f"%(g.Ricell.median(),wi.mean()),"shown",c(g[~wi]) if (~wi).any() else "none","| blip withheld %.3f; blip withheld, inner shown %.3f, reverse %.3f"%(w.mean(),(w&~wi).mean(),(~w&wi).mean()))
