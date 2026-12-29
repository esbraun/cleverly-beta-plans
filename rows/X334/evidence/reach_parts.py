"""Which group and which set of cuts supplies the added variance of a registered contrast.

    python reach_parts.py STUDY GROUP REPLICATES --output OUT

Refits the replicates and prints, for each group (node, level, sign), the reach of each set of cuts,
the number of followers in the deciding cut, the credit and what is added."""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from cleverly.inference import _hidden as h
rows = []
orig_reach, orig_groups, orig_hidden = h._reach, h._groups, h.hidden_variance
log = []
def reach(order, mass, y, alpha, value=None):
    r = orig_reach(order, mass, y, alpha, value)
    # recover the cut
    m = cut = 0; share = 0.0
    if r > 0:
        idx = np.argsort(-order, kind="stable"); seen = np.isfinite(y[idx]); yy = y[idx]
        c = order[idx]; best = None
        cm = np.cumsum(seen); cmass = np.cumsum(mass[idx])
        lo = np.minimum.accumulate(np.where(seen, yy, np.inf)); hi = np.maximum.accumulate(np.where(seen, yy, -np.inf))
        for i in range(len(c)):
            if cm[i] and lo[i] != hi[i]: break
            v = 0.0 if cm[i] == 0 else lo[i]
            q = 1.0 if cm[i] == 0 else h.hazard_bound(int(cm[i]), alpha)
            if abs(q * max(v, 1 - v) * cmass[i] - r) < 1e-9 * r: best = (int(cm[i]), v, i + 1)
        if best: m, share, cut = best
    log.append((r, m, share, cut, len(order), int(np.isfinite(y).sum())))
    return r
h._reach = reach
def hidden(one, zero, alpha):
    log.clear(); value = orig_hidden(one, zero, alpha)
    if value > 0:
        groups = orig_groups(one, zero, alpha)
        p = one.population; total = p.weights.sum(); z = h.reference_quantile(alpha)
        for k, s, e, b in groups:
            rows.append((k, s, np.sqrt(b), np.sqrt((e**2).sum()) / total, np.sqrt(max(0, b - (e**2).sum() / total**2)), np.sqrt(value)))
        rows.append(("reaches", [(round(r / total, 4), m, v, cut, n, f) for r, m, v, cut, n, f in log]))
        print("ADDED", len(rows)); 
        for x in rows: print("  ", x)
        rows.clear()
    return value
import cleverly.inference.influence as infl
for mod in list(sys.modules.values()):
    if getattr(mod, "hidden_variance", None) is orig_hidden: setattr(mod, "hidden_variance", hidden)
a = argparse.ArgumentParser(); a.add_argument("study"); a.add_argument("group"); a.add_argument("n", type=int); a.add_argument("--output", type=Path, required=True)
o = a.parse_args()
from tests.studies.evidence import asymmetric_refit as r
print({k: v for k, v in r.run_study(o.study, stage="scope", jobs=1, cache=None, output=o.output, selected={o.group: set(range(o.n))}).items() if k in ("rows", "failed_keys")})
