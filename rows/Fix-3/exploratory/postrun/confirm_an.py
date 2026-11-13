"""Read confirm.py's files: the rule and every candidate of plan 2.8 on the same fresh fits,
one-sided misses, the SE ratio with a 99% bootstrap interval, corr(se, err) and the oracle-SD
coverage. Lost fits count as misses in the lower-leg coverage ("cov_ll"), as declared.
python confirm_an.py <csv> [<csv> ...]"""
import sys
import numpy as np, pandas as pd
from scipy import stats
z = stats.norm.ppf(0.975)
rng = np.random.default_rng(2)


def rl(psi, se, lo, hi, q):
    f = lambda x: np.log((x - lo) / (hi - x))
    slope = (hi - lo) / ((psi - lo) * (hi - psi))
    c = f(psi); h = q * se * slope
    inv = lambda y: lo + (hi - lo) / (1 + np.exp(-y))
    return inv(c - h), inv(c + h)


for path in sys.argv[1:]:
    head = open(path).readline().strip().split(",")
    d = pd.read_csv(path, names=head + (["err"] if "err" not in head else []), skiprows=1)
    d = d[d.label != "label"]  # a later chunk's header line, when its columns differed
    for col in ("r", "truth", "psi", "se", "nu", "kish", "bound_low", "bound_high", "rule_lower", "rule_upper"):
        d[col] = pd.to_numeric(d[col], errors="coerce")
    lost = d[d.psi.isna()].r.nunique()
    d = d[d.psi.notna()]
    print(path, "draws", d.r.nunique() + lost, "lost", lost)
    for est, g in d.groupby("estimand"):
        R = len(g) + lost
        err = (g.psi - g.truth).to_numpy(); se = g.se.to_numpy(); t = g.truth.to_numpy()
        wh = g.withheld.fillna("").to_numpy() != ""
        qn = np.full(len(g), z)
        qm = stats.t.ppf(0.975, np.maximum(g.nu.to_numpy(), 5))
        qk = stats.t.ppf(0.975, np.maximum(g.kish.to_numpy(), 5))
        out = {}
        out["rule"] = (g.rule_lower.to_numpy() <= t) & (t <= g.rule_upper.to_numpy()) & ~wh
        out["id_normal"] = np.abs(err) <= qn * se
        out["id_moment_t"] = np.abs(err) <= qm * se
        out["id_kish_t"] = np.abs(err) <= qk * se
        bounded = np.isfinite(g.bound_low.to_numpy()).all()
        if bounded:
            lo, hi = g.bound_low.to_numpy(), g.bound_high.to_numpy()
            inside = (g.psi.to_numpy() > lo) & (g.psi.to_numpy() < hi)
            for nm, q in (("rl_normal", qn), ("rl_moment_t", qm)):
                a, b = rl(g.psi.to_numpy(), se, lo, hi, q)
                out[nm] = (a <= t) & (t <= b) & inside & ~wh
        sd = err.std(ddof=1)
        idx = rng.integers(0, len(g), size=(2000, len(g)))
        boot = se[idx].mean(1) / err[idx].std(1, ddof=1)
        blo, bhi = np.quantile(boot, [0.005, 0.995])
        print(f"  {est}: R={R} se_ratio={se.mean()/sd:.4f} [{blo:.4f},{bhi:.4f}] rms_ratio={np.sqrt((se**2).mean())/sd:.4f}"
              f" bias/sd={err.mean()/sd:.3f} corr(se,err)={np.corrcoef(se, err)[0,1]:.3f}"
              f" oracle_sd_cov={(np.abs(err) <= z*sd).mean():.4f} withheld={wh.mean():.4f} nu_med={np.median(g.nu):.1f} kish_med={np.median(g.kish):.1f}")
        for nm, c in out.items():
            k = int(c.sum()); ci = stats.binomtest(k, R).proportion_ci(0.99)
            print(f"     {nm:12s} cov_ll={k/R:.4f} [{ci.low:.4f},{ci.high:.4f}]")
        if bounded:
            a, b = g.rule_lower.to_numpy(), g.rule_upper.to_numpy()
            print(f"     rule misses: interval below truth {np.mean(b < t):.4f}, above truth {np.mean(a > t):.4f}")
        else:
            print(f"     moment-t misses: interval below truth {np.mean(err < -qm*se):.4f}, above {np.mean(err > qm*se):.4f};"
                  f" kish-t: below {np.mean(err < -qk*se):.4f}, above {np.mean(err > qk*se):.4f}")
    if "ho_sparse" in path:
        w = d.pivot(index="r", columns="estimand", values=["psi", "truth", "rule_lower", "rule_upper", "se"])
        e1 = w["psi"]["ey[1]"] - w["truth"]["ey[1]"]
        ta = w["truth"]["ate"]; miss_above = w["rule_lower"]["ate"] > ta; miss_below = w["rule_upper"]["ate"] < ta
        print("  ate rule miss with interval above truth, by sign of ey[1] error: e1>0", round(miss_above[e1 > 0].mean(), 4),
              "e1<0", round(miss_above[e1 < 0].mean(), 4), "| below truth: e1>0", round(miss_below[e1 > 0].mean(), 4),
              "e1<0", round(miss_below[e1 < 0].mean(), 4))
        print("  corr(se_ate, err_ey1)", round(np.corrcoef(w["se"]["ate"], e1)[0, 1], 3),
              "share of ate SE^2 from ey1 arm (median se_ey1^2/se_ate^2)", round(float(np.median(w["se"]["ey[1]"]**2 / w["se"]["ate"]**2)), 3))
