import numpy as np, pandas as pd
from tests.studies import ltmle_repeated_law as L
for name, M in (("binary", L.BINARY), ("continuous", L.CONTINUOUS)):
    frame, p = M.paths, M.paths["p"].to_numpy()
    for plan in ("never", "always", "rule"):
        seq = M.regressions(plan, 3); total = 0.0; parts = []; ncells = []
        for t in range(1, 4):
            mask = M.followed(plan, t)
            W = np.where(mask, 1.0/M.cumulative(plan, t), 0.0)
            step2 = np.where(mask, (seq[t]-seq[t-1])**2, 0.0)
            cols = M.history(t, "full")
            df = pd.DataFrame({c: frame[c].to_numpy() for c in cols}); df["p"]=p*mask; df["W2s"]=W**2*step2*p*mask; df["W"]=W
            g = df[mask].groupby(cols).agg(p=("p","sum"), W2s=("W2s","sum"), W=("W","first"))
            # cell loss: W_c^2 sigma_c^2 = W2s/p
            loss = (g.W2s/g.p).sum(); parts.append(loss); ncells.append(len(g))
            # smallest expected follower count weighted by loss
        var = M.eif_sd(plan,3)**2
        Ltot = sum(parts)
        pred = {n: round(np.sqrt(max(0,1-Ltot/(n*var))),4) for n in (2000,8000,16000,32000)}
        print(name, plan, "cells", ncells, "L/var", round(Ltot/var,1), "pred SE/eif", pred)
