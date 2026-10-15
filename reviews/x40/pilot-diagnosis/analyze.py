import json, sys, numpy as np
from tests.studies import mtp_boundaries_common as common
recs = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
n = recs[0]["n"]; t_ey = common.truth("p4", "B"); t_ate = common.contrast("p4")
print(f"n={n} draws={len(recs)}  efficient SD of ate/sqrt(n)={common.BOUNDS['p4']/np.sqrt(n):.5f}")
for tag in ("ltmle", "sdr", "sdro", "sdrclip", "sdrcf", "or"):
    if f"{tag}_ate" not in recs[0]: continue
    for est, truth in (("ate", t_ate), ("ey", t_ey)):
        x = np.array([r[f"{tag}_{est}"] for r in recs])
        sd = x.std(ddof=1)
        if tag == "or":
            print(f"  {tag:6s} {est:3s} mean-truth={x.mean()-truth:+.5f} SD={sd:.5f}"); continue
        se = np.array([r[f"{tag}_{est}_se"] for r in recs])
        cov = np.mean(np.abs(x - truth) <= 1.959964 * se)
        print(f"  {tag:6s} {est:3s} mean-truth={x.mean()-truth:+.5f} SD={sd:.5f} meanSE={se.mean():.5f} ratio={se.mean()/sd:.3f} cov={cov:.3f}")
g = lambda k: np.array([r[k] for r in recs])
if "sdro_ey" in recs[0]:
    d = g("sdr_ey") - g("sdro_ey")
    print(f"  SDR minus SDR-oracle-m1 (ey): SD={d.std(ddof=1):.5f}  corr with SDR-oracle={np.corrcoef(d, g('sdro_ey'))[0,1]:+.3f}")
if "ltmle_ey" in recs[0] and "sdr_ey" in recs[0]:
    d = g("sdr_ey") - g("ltmle_ey"); print(f"  SDR minus LTMLE (ey): SD={d.std(ddof=1):.5f}")
    print(f"  IC SD mean: ltmle={g('ltmle_icsd').mean():.3f} sdr={g('sdr_icsd').mean():.3f}" + (f" oracle={g('or_ey_sd').mean():.3f}" if 'or_ey_sd' in recs[0] else ""))
if "r12max" in recs[0]:
    m = g("r12max"); dd = np.abs(g("sdr_ey") - g("sdro_ey")) if "sdro_ey" in recs[0] else None
    print(f"  max r1*r2 per draw: median={np.median(m):.1f} q90={np.quantile(m,.9):.1f} max={m.max():.1f}; mean r1max={g('r1max').mean():.1f}")
    if dd is not None: print(f"  corr(|SDR - SDR-oracle-m1|, max r1 r2)={np.corrcoef(dd, m)[0,1]:+.3f}")
rng = np.random.default_rng(0)
for tag in ("ltmle", "sdr", "sdro", "sdrclip"):
    if f"{tag}_ate" not in recs[0]: continue
    x, se = g(f"{tag}_ate"), g(f"{tag}_ate_se")
    b = [se[i].mean() / x[i].std(ddof=1) for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
    print(f"  {tag} ate SE ratio 95% bootstrap [{np.quantile(b,.025):.3f}, {np.quantile(b,.975):.3f}]")
