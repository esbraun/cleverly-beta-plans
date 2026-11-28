"""Fix-18 Stage 4 reading (plan.md, Stage 4, declared readings). Run from this folder's parent.

python summarize4.py            prints the mutation control, then every arm, then the branches."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S12 = HERE.parent / "stage12"
RNG = np.random.default_rng(20261128)
BAND = 2  # index of A2 in [3.5, 4.4) in run4.BANDS


def load(arm, label="scale at 2"):
    if arm in ("stage2", "stage3"):  # the flat rows of stage12/run.py
        rows = [json.loads(l) for l in open(S12 / f"{arm}.jsonl")]
        return sorted([dict(rep=r["replicate"], band=None, **{k: r[k] for k in
                       ("estimate", "se", "truth", "curve_var", "pn_d0", "var_d0")}) for r in rows],
                      key=lambda r: r["rep"])
    path = HERE / f"{arm}.jsonl"
    if not path.exists():
        return None
    rows = [json.loads(l) for l in open(path)]
    out = []
    for r in rows:
        cn = dict(r["contrasts"][label]); b = r["bands"][BAND]
        out.append(dict(rep=r["replicate"], band=b[4] / b[3], **cn))
    return sorted(out, key=lambda r: r["rep"])


def stats(rows):
    g = {k: np.array([r[k] for r in rows], dtype=float) for k in
         ("estimate", "se", "curve_var", "pn_d0", "var_d0")}
    truth = rows[0]["truth"]
    est, se = g["estimate"], g["se"]
    V = est.var(ddof=1); R = est - truth - g["pn_d0"]
    boot = []
    for _ in range(2000):
        i = RNG.integers(0, len(est), len(est))
        boot.append(se[i].mean() / est[i].std(ddof=1))
    k = int(np.sum(np.abs(est - truth) <= 1.959964 * se)); m = len(est)
    from scipy.stats import beta
    lo = beta.ppf(0.005, k, m - k + 1) if k > 0 else 0.0
    hi = beta.ppf(0.995, k + 1, m - k) if k < m else 1.0
    band = [r["band"] for r in rows if r["band"] is not None]
    return dict(
        draws=m, var_R=R.var(ddof=1) / V, mean_R=R.mean() / np.sqrt(V),
        curve=float(np.median(g["curve_var"] / g["var_d0"])),
        band=float(np.median(band)) if band else None,
        se_ratio=se.mean() / np.sqrt(V), se_ratio_99=tuple(np.percentile(boot, [0.5, 99.5])),
        coverage=k / m, coverage_99=(lo, hi))


def checks(x, o):
    c1 = x["var_R"] <= o["var_R"] + 0.02 and abs(x["mean_R"]) <= 0.10
    c2 = None if x["band"] is None else abs(x["band"] - o["band"]) <= 0.05
    c3 = abs(x["curve"] - o["curve"]) <= 0.05
    c4 = x["se_ratio_99"][0] <= 1.0 <= x["se_ratio_99"][1]
    return c1, c2, c3, c4


def branch(x, o, base):
    c1, c2, c3, c4 = checks(x, o)
    if c1 and c2 and c3 and c4:
        return "A (this n)"
    if (x["curve"] - o["curve"] > 0.05) or (x["band"] is not None and x["band"] - o["band"] > 0.05):
        return "B"
    if c2 and x["curve"] < o["curve"] - 0.05:
        return "E"
    half_r = x["var_R"] <= (base["var_R"] + o["var_R"]) / 2
    half_b = x["band"] is not None and base.get("band") is not None and \
        abs(x["band"] - o["band"]) <= abs(base["band"] - o["band"]) / 2
    return "C" if (half_r and (half_b or base.get("band") is None)) else "D"


def show(name, s):
    print(f"{name:8s} draws {s['draws']}  Var(R)/V {s['var_R']:.4f}  mean R/SD {s['mean_R']:+.4f}  "
          f"curve {s['curve']:.4f}  band {s['band'] if s['band'] is None else round(s['band'], 4)}  "
          f"SE ratio {s['se_ratio']:.4f} (99% {s['se_ratio_99'][0]:.4f}, {s['se_ratio_99'][1]:.4f})  "
          f"coverage {s['coverage']:.4f} (99% {s['coverage_99'][0]:.3f}, {s['coverage_99'][1]:.3f})")


def main():
    have = {a: load(a) for a in ("4a", "4b", "4d", "4e", "4f", "4g")}
    s3 = stats(load("stage3")); s2 = stats(load("stage2"))
    show("stage3", s3); show("stage2", s2)
    if have["4e"]:
        o = stats(have["4e"])
        c = checks(s3, o)
        print("mutation control (Stage 3 as candidate vs 4e): checks 1,3,4 =", c[0], c[2], c[3],
              "-> PASS" if not (c[0] or c[2] or c[3]) else "-> CONTROL FAILED, stop")
    for arm, oracle, base in (("4a", "4e", s3), ("4d", "4e", s3), ("4f", "4e", s3), ("4b", "4g", s2)):
        if have[arm] and have[oracle]:
            x, o = stats(have[arm]), stats(have[oracle])
            show(arm, x); show(oracle, o)
            print(f"  {arm} vs {oracle}: checks {checks(x, o)}  branch {branch(x, o, base)}")
    c4 = load("4c")
    if c4:
        x = stats(c4); show("4c scale", x)
        up = stats(load("4c", "up")); show("4c up", up)
        ok = x["var_R"] <= 0.04 and abs(x["curve"] - 1.03) <= 0.05 and up["se_ratio"] >= 0.93
        print("  check 6:", "pass" if ok else "fail")


if __name__ == "__main__":
    main()
