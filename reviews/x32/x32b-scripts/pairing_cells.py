"""Smallest cell of the SDR pairing learner (followers keyed on Y<t), and P(unseen) per fold fit."""
import sys; sys.path.insert(0, "/home/claude/cleverly-tmle")
import numpy as np
from tests.studies import ltmle_repeated_law as L
P = L.BINARY.paths; p = P["p"].to_numpy()
for plan in ("never", "always", L.RULE):
    for t in (1, 2, 3):
        fol = L.followed_mask(P, plan, t)  # fit rows of Q_t: follow and observed through t
        keys = [f"Y{s}" for s in range(1, t)]
        if keys:
            g = P[fol].assign(p=p[fol]).groupby(keys)["p"].sum()
            smallest = float(g.min()); ncell = len(g)
        else:
            smallest = float(p[fol].sum()); ncell = 1
        for n in (2_400, 1_600):
            print(f"{str(plan):8s} t={t} cells={ncell} min mass={smallest:.4f} n_train={n} "
                  f"E[count]={smallest*n:.0f} P(any unseen)<={ncell*(1-smallest)**n:.2e}")
