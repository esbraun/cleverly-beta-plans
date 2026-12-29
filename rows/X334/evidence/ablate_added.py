"""The added variance of a registered contrast with one part of the rule left out at a time.

    python ablate_added.py STUDY GROUP N --output OUT

Prints the mean of sqrt(1 + added / curve variance) over the first N replicates for: the rule; nodes
summed as variances; no cuts over full weights (set 2); no cuts by prediction (set 3); only cuts that
hold no event (value 0); both of the first two. The refit itself runs the shipped rule."""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, ".")
import cleverly  # noqa: F401
from cleverly.inference import _hidden as h
from tests.studies.evidence import asymmetric_refit as r
orig_reach, orig_hidden, orig_cuts = h._reach, h.hidden_variance, h._cuts
state = dict(full=True, pred=True, ones=True)
def reach(order, mass, y, alpha, value=None):
    if value is not None and not state["pred"]: return 0.0
    if not state["ones"]:
        if value == 1: return 0.0
        y = np.where(y == 1, 0.5, y)  # a run of ones stays distinct from a run of zeros
        if value is None:
            out = orig_reach(order, mass, y, alpha, 0) if np.isfinite(y).any() else orig_reach(order, mass, y, alpha)
            return out
    return orig_reach(order, mass, y, alpha, value)
def cuts(weight, mass, y, prediction, alpha):
    if np.array_equal(weight, mass) and not state["full"]: return 0.0
    return orig_cuts(weight, mass, y, prediction, alpha)
def value(one, zero, alpha, quad):
    groups = h._groups(one, zero, alpha); p = one.population; total = p.weights.sum()
    if not groups: return 0.0
    sq = np.sum([e**2 for _, _, e, _ in groups], axis=0); co = np.sum([s * e for _, s, e, _ in groups], axis=0)
    f = np.minimum(1.0, np.divide(co**2, sq, out=np.ones_like(sq), where=sq > 0)); parts = np.zeros(len(p.nodes))
    for k, _, e, b in groups: parts[k] += max(0.0, b - np.sum(f * e**2) / total**2)
    return float(parts.sum()) if quad else float(np.sqrt(parts).sum() ** 2)
seen = {}
def hidden(one, zero, alpha):
    v = orig_hidden(one, zero, alpha)
    h._reach, h._cuts = reach, cuts
    try:
        row = {}
        for name, s, q in (("rule", {}, 0), ("nodes as variances", {}, 1), ("no full-weight cuts", {"full": False}, 0), ("no prediction cuts", {"pred": False}, 0), ("no all-event cuts", {"ones": False}, 0), ("no full-weight cuts, nodes as variances", {"full": False}, 1)):
            state.update(full=True, pred=True, ones=True); state.update(s); row[name] = value(one, zero, alpha, q)
    finally: h._reach, h._cuts = orig_reach, orig_cuts
    seen[round(v, 16)] = row
    return v
for mod in list(sys.modules.values()):
    if getattr(mod, "hidden_variance", None) is orig_hidden and mod is not h: setattr(mod, "hidden_variance", hidden)
h.hidden_variance = hidden
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("study"); a.add_argument("group"); a.add_argument("n", type=int); a.add_argument("--output", type=Path, required=True); o = a.parse_args()
    r.run_study(o.study, stage="scope", jobs=1, cache=None, output=o.output, selected={o.group: set(range(o.n))})
    d = pd.read_csv(o.output / o.study / "contrast.csv"); out = []
    for v, c in zip(d.added_variance, d.curve_se):
        row = seen.get(round(v, 16)) or {}
        out.append({k: np.sqrt(1 + x / c**2) for k, x in row.items()})
    print(o.group, len(out)); print(pd.DataFrame(out).agg(["mean", "median", "max"]).round(3).T.to_string())
