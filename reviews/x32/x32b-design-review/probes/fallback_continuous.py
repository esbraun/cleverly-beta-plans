"""Expected fallback-read mass of saturated cell-mean outcome regressions under a tilt, X32a law.

At node t a row at risk reads m_t(H_t, a) at both arms.  The cell (H_t, a) is unseen when no
training row has that history, arm a and C_t = 1.  Mass = E[ sum_a q_t(a|H_t) 1{cell unseen} ]
over rows at risk, with the training size n_train.  Delta = 2 and 0.5."""
import sys
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/fcb0e0b2-2b05-54d9-a2f7-87aa224bfcaa/scratchpad/x32b-review")
import numpy as np, pandas as pd
from tests.studies import ltmle_repeated_law as L
import ipsi_law_check as K
P = L.with_latent(L.CONTINUOUS.paths); w = P["p"].to_numpy()
for t in (2, 3):
    cols = K.hist(t)
    risk = K.risk(P, t)
    df = P[cols].copy(); df["p"] = w
    df["risk"] = risk; df["obs1"] = risk & (P[f"A{t}"] == 1) & (P[f"C{t}"] == 1); df["obs0"] = risk & (P[f"A{t}"] == 0) & (P[f"C{t}"] == 1)
    g = df.assign(pr=df.p * df.risk, p1=df.p * df.obs1, p0=df.p * df.obs0).groupby(cols)[["pr", "p1", "p0"]].sum()
    pi = (g.p1 + 0) # placeholder
    # treatment prob in cell among at-risk
    a1 = df.assign(pa=df.p * (risk & (P[f"A{t}"] == 1))).groupby(cols)["pa"].sum() / g.pr
    for delta in (0.5, 2.0):
        q1 = delta * a1 / (delta * a1 + 1 - a1)
        for n in (2000, 8000, 16000, 32000):
            for label, ntr in (("in-sample", n), ("5-fold", int(0.8 * n))):
                unseen1 = (1 - g.p1) ** ntr; unseen0 = (1 - g.p0) ** ntr
                mass = float(np.sum(g.pr * (q1 * unseen1 + (1 - q1) * unseen0)) / g.pr.sum())
                print(f"t={t} delta={delta} n={n} {label}: fallback-read mass {mass:.2e}  (cells {len(g)}, min obs cell mass {min(g.p1[g.p1>0].min(), g.p0[g.p0>0].min()):.2e})")
