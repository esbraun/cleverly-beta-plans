"""Rev 2 pilot: arms in which targeting moves the estimate, with the untargeted plug-in beside it.

Run from a cleverly-tmle checkout: PYTHONPATH=. python pilot_arms.py ARM N R JOBS OUT.csv
ARM: tables (law tables), drift (outcome regression 0.5, true mechanisms), guarded (DR-TMLE, low vs mid).
"""
import sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import canonical_composite_drtmle as c

def value(name, p):  # p: label -> mean
    kind, _, pair = name.partition("[")
    if name in ("ey0", "ey1"): return p[int(name[2])]
    if kind == "ey": return p[pair[:-1]]
    a, b = (1, 0) if not pair else pair[:-1].split(" vs ")
    x, y = p[a], p[b]; odds = lambda q: q / (1 - q)
    return x - y if kind == "ate" else np.log(x / y) if kind == "rr" else np.log(odds(x) / odds(y))

def fits(frame, law, arm):
    mu = np.full_like(law.mu, 0.5) if arm == "drift" else None
    guard = ("Q", "g") if arm == "guarded" else ()
    if arm != "guarded": yield c.fit_cleverly(frame, law, guard=guard, mu=mu, simultaneous=False)
    if law.arms == 3:
        old = c.TMLE, c.DRTMLE
        c.TMLE = lambda **k: old[0](reference="mid", **k); c.DRTMLE = lambda **k: old[1](reference="mid", **k)
        try: yield c.fit_cleverly(frame, law, guard=guard, mu=mu, simultaneous=False)
        finally: c.TMLE, c.DRTMLE = old

def one(key, arm, n, rep):
    warnings.simplefilter("ignore")
    law = c.LAWS[key]; frame, truth = c.draw_from_seed(key, n, 92390000 + rep)
    labels = [0, 1] if law.arms == 2 else ["low", "mid", "high"]
    true = {l: truth[f"ey{l}" if law.arms == 2 else f"ey[{l}]"] for l in labels}
    out, seen = [], set()
    for r in fits(frame, law, arm):
        psi = {r.data.arm_label(k): float(np.mean(r.nuisance.scaler.unscale_levels(r.nuisance.outcome.arms[k]))) for k in r.data.arm_codes}
        psi = {(int(float(k)) if law.arms == 2 else k): v for k, v in psi.items()}
        for name, e in r.estimates.items():
            if name in seen or "high vs" in name or (arm == "guarded" and "low vs mid" not in name): continue
            seen.add(name); t = value(name, true); ratio = name[:2] in ("rr", "or")
            lo, hi = e.ci; est = e.psi
            if ratio: lo, hi, est = np.log([lo, hi, est])
            u = value(name, psi)
            out.append((key, name, est - t, e.std_error, bool(lo <= t <= hi), u - t, bool(abs(u - t) <= 1.959964 * e.std_error), abs(est - u) / e.std_error, e.support.label))
    return out

arm, n, R, J, path = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5]
t0 = time.time(); laws = (c.THREE_ARM,) if arm == "guarded" else (c.BINARY, c.THREE_ARM)
o = Parallel(J, batch_size=20)(delayed(one)(k, arm, n, i) for k in laws for i in range(R))
d = pd.DataFrame([x for y in o for x in y], columns=["law", "name", "err", "se", "cov", "uerr", "ucov", "moved", "lab"])
d.to_csv(path, index=False)
g = d.groupby(["law", "name"]).agg(n=("err", "size"), bias=("err", "mean"), sd=("err", "std"), se=("se", "mean"), cov=("cov", "mean"), usd=("uerr", "std"), ubias=("uerr", "mean"), ucov=("ucov", "mean"), moved=("moved", "median"), sup=("lab", lambda s: (s == "supported").mean()))
g.insert(5, "ratio", g.se / g.sd); g["uratio"] = g.se / g.usd
print(arm, "n", n, "R", R, "wall", round(time.time() - t0, 1)); print(g.round(4).to_string())
