"""What "any constant level withholds" costs, and what the ceiling share gives back.

usage: price.py LAW ltmle|sdr|hazard N SEED0 DRAWS.  end-of-study laws q<share>_p<risk in level>_o<other risk>,
survival laws s<visits>_q<share>_h<hazard in level>_o<other hazard>.
Prints by estimate the draws with a constant level, and how often the shown interval (``e.ci``) covers, and the draws a ceiling
share of .05 would give back.
"""
import re, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from ceiling import report

law, est, n, s0, B = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
p = {k: float(v) for k, v in re.findall(r"([a-z])([\d.]+)", law)}
T = int(p.get("s", 0))
q = p["q"]
rows = []
for s in range(s0, s0 + B):
    g = np.random.default_rng(s)
    w = g.uniform(size=n)
    a = g.binomial(1, 0.4, n)
    follow = a == (w > 1 - q)
    if T:
        h = np.where((a == 1) & (w > 1 - q), p["h"], p["o"])
        t = g.geometric(h)
        on = follow & (a == 1)
        if T <= 2 and not any((t[on] >= k).any() and not (t[on] == k).any() for k in range(1, T + 1)):
            continue
        f = pd.DataFrame(dict(W=w, A=a, **{f"Y{k}": np.where(t < k, np.nan, (t == k) * 1.0) for k in range(1, T + 1)}))
        kw = dict(outcome=[f"Y{k}" for k in range(1, T + 1)], treatment="A")
        hs = [k for k in range(1, T + 1)]
        truth = {k: q * (1 - (1 - p["h"]) ** k) + (1 - q) * (1 - (1 - p["o"]) ** k) for k in hs}
        base = {k: 1 - (1 - p["o"]) ** k for k in hs}
    else:
        y = g.binomial(1, np.where((a == 1) & (w > 1 - q), p["p"], p["o"]))
        on = follow & (a == 1)
        if not on.any() or np.ptp(y[on]):
            continue
        f = pd.DataFrame(dict(W=w, A=a, Y=y))
        kw = dict(outcome="Y", treatment=["A"])
        truth, base = {1: q * p["p"] + (1 - q) * p["o"]}, {1: p["o"]}
    rule = DynamicRegimen("rule", (lambda h: (h["W"] > 1 - q).astype(float),), rule_kind="known")
    r = {"ltmle": LTMLE, "hazard": LTMLE, "sdr": SDR}[est]({"never": 0, "rule": rule}, reference="never", outcome_learner=Log() if est == "hazard" else Lin(),
        treatment_learner=Log(), n_folds=1, random_state=0, **({"survival_model": "hazard"} if est == "hazard" else {})).fit(f, baseline=["W"], time_varying=[[]] * max(T, 1), **kw)
    for name, (sh, seen) in report(r).items():
        label, _, k = r.parameter_index[name]
        if "rule" not in label:
            continue
        x = truth[k] - (base[k] if "vs" in label else 0)
        e = r.estimates[name]
        lo, hi = e.ci if e.supplies_inference else (np.nan, np.nan)
        rows.append((("vs" if "vs" in label else "mean"), k, bool(seen), sh, abs(e.psi - x) <= 1.96 * e.plugin_std_error, e.supplies_inference, lo <= x <= hi))
d = pd.DataFrame(rows, columns=["est", "t", "flat", "share", "cov", "shown", "hit"])
for (e, k), g in d.groupby(["est", "t"]):
    c = g[g.flat]
    if c.empty:
        continue
    z = c[c.share <= .05]
    print(f"{law} {est} n={n} {e} t={k} draws {B} flagged {len(c)} shown today {c.shown.sum()} covers {c.hit.sum()} "
          f"({c.hit[c.shown].mean():.3f}; 1.96 SE {c['cov'].mean():.3f}) | share up to .05: {len(z)} covers {z.hit.sum()}", flush=True)
