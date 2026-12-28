"""few_cluster_cost.py DESIGN CLUSTERS DRAWS SIZES FIRST [OUT.parquet]: registered draws of few-cluster-longitudinal-designs, by estimate name.

The property stream, both fits with the estimated mechanism, every declared estimate including the contrasts
against `always` that the study composes.  One line per estimate: the share newly withheld (raw zeros apart) by
the ratio alone and by each reach, with the coverage of those draws, and the coverage with a withheld interval as a miss.
"""
import os, sys, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from scipy.stats import beta, t as student
from cleverly.inference.influence import influence_variance
from tests.studies import few_cluster_longitudinal_designs as S
from reach_variants import ARMS, VARIANTS, fit_reach

name, J, draws, sizes, first = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
out = sys.argv[6] if len(sys.argv) > 6 else None
design = S.law.DESIGNS_BY_NAME[name]; truths = S.estimand_truths(name); crit = student.ppf(.975, J - 2); rows = []; lost = 0
for i in range(first, first + draws):
    frame = S.law.draw(design, J, sizes, S.draw_seed(name, sizes, J, i, S.PROPERTY_STREAM), latent="scaled")
    for config in S.fits_of(design, J):
        if S.mechanism_of(config) != "estimated": continue
        ARMS.clear()
        try: r, _ = S.fit_draw(design, frame, J, S.family_of(config), "estimated")
        except Exception: lost += 1; continue
        fits = S._fits_by_index(r); reach = {k: fit_reach(r, f) for k, f in fits.items()} if next(iter(fits.values())).steps else None
        for e in S.estimands(name):
            keys = [(a, e.cause, e.horizon) for a in (e.regimen, e.versus) if a is not None]
            if any(k not in fits for k in keys): continue
            x = r.estimates[e.name] if e.name in r.estimates else S.compose(r, e)
            curve = fits[keys[0]].influence_curve_scaled - (fits[keys[1]].influence_curve_scaled if len(keys) > 1 else 0)
            se = np.sqrt(influence_variance(curve, r.data.cluster))
            rows.append(dict(fit=S.family_of(config), kind=e.kind, name=f"{e.regimen}-{e.versus or ''}@{e.horizon}", i=i, R=x.bound_ratio, clip=max(r._max_truncated(fits[k])[0] for k in keys), cov=int(abs(x.psi - truths[e.name]) <= crit * x.plugin_std_error), **({v: sum(reach[k][v] for k in keys) / se for v in VARIANTS} if reach else dict.fromkeys(VARIANTS, np.nan))))
T = pd.DataFrame(rows); T["design"], T["J"], T["sizes"], T["lost"] = name, J, sizes, lost
if out: T.to_parquet(out)


def report(T):
    for key, g in T.groupby(["design", "J", "sizes", "fit", "kind", "name"]):
        now = g["clip"] <= .05; low = now & (g.R < .95) & (g.R > 0); line = []
        for v in ("ratio", *VARIANTS):
            w = low if v == "ratio" else low & (g[v] >= .65); k, n = int(w.sum()), len(g)
            line.append(f"{v} {k / n:.3f} ({beta.ppf(.025, k, n - k + 1) if k else 0:.3f}) cov {g[w]['cov'].mean():.3f} miss-count {(g['cov'] * now * ~w).mean():.3f}")
        print(*key, "n", len(g), f"cov {g['cov'].mean():.3f} |", " | ".join(line))
if __name__ == "__main__" and not out: report(T); print("lost fits", lost)
