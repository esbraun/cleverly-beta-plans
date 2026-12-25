import sys,pandas as pd,numpy as np
D=pd.concat([pd.read_parquet(p) for p in sys.argv[1:]]); D["R"]=D.se/np.sqrt(D.ser**2+D.B**2); D["cov"]=(D.lo<=D.t)&(D.t<=D.hi); D["cov0"]=(D.lo0<=D.t)&(D.t<=D.hi0); D["w"]=D.st=="truncated_cumulative_plugin"
for (c,k),g in D.groupby(["cfg","k"],sort=False):
    f=lambda m:f"{m.mean():.2f}/{g['cov'][~m].mean():.3f}" if (~m).any() else "1.00/-"
    print(f"{c:52s} {k:6s} n{len(g)} share {g.share.mean():.3f} cov {g['cov'].mean():.3f} ref {g.cov0.mean():.3f} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.2f} ref {np.sqrt((g.se0**2).mean())/g.psi0.std():.2f} bias/SD {(g.psi.mean()-g.t.iloc[0])/g.psi.std():+.2f} R med {g.R.median():.3f} | wh/kept T1 {f(g.w)} "+" ".join(f"R<{t} {f(g.R<t)}" for t in (.85,.91,.95)))
