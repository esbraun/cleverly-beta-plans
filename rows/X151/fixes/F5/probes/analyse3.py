"""Summarise f5_iso.py output: SE ratio (rms se / sd psi) and coverage, library vs variance-only
calibration (iso, platt; same reference quantile as the library's interval), and refits isoT/plattT.
Usage: python analyse3.py OUT.csv [...]"""
import sys
import numpy as np, pandas as pd
from scipy.stats import beta

def cp(k, n, a=0.01):
    return (beta.ppf(a / 2, k, n - k + 1) if k else 0.0, beta.ppf(1 - a / 2, k + 1, n - k) if k < n else 1.0)

print(f"{'spec':18s} {'var':6s} {'est':4s} {'R':>4s} {'sd':>7s} {'bias/sd':>7s} {'SEr':>6s} {'cov':>6s} {'cov99lo':>7s}"
      f" {'SEr_iso':>7s} {'cov_iso':>7s} {'SEr_pl':>6s} {'cov_pl':>6s} {'sup':>5s} {'kish_t':>6s} {'kish_c':>6s} {'blocks':>6s}")
for path in sys.argv[1:]:
    d = pd.read_csv(path)
    for (spec, v, e), g in d.groupby(["spec", "variant", "est"], sort=False):
        sd = g.psi.std(); q = (g.hi_ci - g.lo_ci) / (2 * g.se)
        cov = ((g.lo_ci <= g.truth) & (g.truth <= g.hi_ci)); k = int(cov.sum()); n = len(g)
        out = f"{spec:18s} {v:6s} {e:4s} {n:4d} {sd:7.4f} {(g.psi.mean()-g.truth.iloc[0])/sd:+7.3f} {np.sqrt((g.se**2).mean())/sd:6.3f} {k/n:6.3f} {cp(k,n)[0]:7.3f}"
        for nm in ("iso", "platt"):
            c = "se_" + nm
            if c in g and g[c].notna().all():
                cv = (np.abs(g.psi - g.truth) <= q * g[c]).mean()
                out += f" {np.sqrt((g[c]**2).mean())/sd:{7 if nm=='iso' else 6}.3f} {cv:{7 if nm=='iso' else 6}.3f}"
            else:
                out += " " * (16 if nm == "iso" else 14)
        out += f" {(g.label=='supported').mean():5.2f} {g.kish_t.median():6.1f} {g.kish_c.median():6.1f} {g.nblocks.median():6.0f}"
        print(out)
