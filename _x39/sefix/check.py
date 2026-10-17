"""Validate eng.Plan against cleverly's stored band-pilot fits (same seeds), and time it."""
import json
import sys
import time

import numpy as np

sys.path[:0] = ["/home/claude/x39-head-wt/src", "/home/claude/x39-head-wt"]
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x39/sefix")
import eng  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import long_horizon_design as D  # noqa: E402

config, plans, n = D.band_config("S2")
recs = [json.loads(x) for x in open("/home/claude/cleverly-beta-plans/_x39/banddiag/fit_S2_64000_a.jsonl")][:3]
for rec in recs:
    df = law_.draw(5, 3, n, rec["seed"], config.law)
    t0 = time.time()
    fr = eng.sample_frame(df, 5, 3)
    p = fr.p
    est = {}
    curves = {}
    for pl in plans:
        P = eng.Plan(fr, pl)
        psi, Dc = P.run(p, warm=False, keep=True)
        est[f"ey_regimen[{pl}]"] = (psi, eng.se_of(p, Dc, n))
        curves[pl] = (psi, Dc)
    for pl in plans[1:]:
        dpsi = curves[pl][0] - curves["low"][0]
        dD = curves[pl][1] - curves["low"][1]
        est[f"ate_regimen[{pl} vs low]"] = (dpsi, eng.se_of(p, dD, n))
    t1 = time.time()
    worst_psi = max(abs(est[nm][0] - ps) for nm, ps in zip(rec["names"], rec["psi"]))
    worst_se = max(abs(est[nm][1] / s - 1) for nm, s in zip(rec["names"], rec["se"]))
    print(f"rep {rec['replicate']}: max |psi diff| {worst_psi:.2e}, max |se rel diff| {worst_se:.2e}, fit 6 plans {t1 - t0:.2f}s")
    # bootstrap timing
    Ps = {pl: eng.Plan(fr, pl) for pl in plans}
    for pl in plans:
        Ps[pl].run(p, warm=False, keep=True)
    rng = np.random.default_rng(0)
    t0 = time.time()
    for b in range(20):
        c = rng.multinomial(n, np.full(n, 1.0 / n)) / n
        for pl in plans:
            Ps[pl].run(c)
    print(f"  bootstrap 6 plans: {(time.time() - t0) / 20:.3f}s per resample")
    t0 = time.time()
    for b in range(20):
        c = rng.multinomial(n, np.full(n, 1.0 / n)) / n
        Ps["high"].run(c)
    print(f"  bootstrap high only: {(time.time() - t0) / 20:.3f}s per resample")
