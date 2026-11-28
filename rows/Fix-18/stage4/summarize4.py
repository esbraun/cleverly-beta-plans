"""Fix-18 Stage 4 reading (plan.md, Stage 4, declared readings). Run from this folder's parent.

python summarize4.py            prints the mutation control, then every arm, then the branches."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S12 = HERE.parent / "stage12"
RNG = np.random.default_rng(20261128)
BAND, UPPER = 2, 3  # indices of A2 in [3.5, 4.4) and [4.4, 5.5) in run4.BANDS


def load(arm, label="scale at 2"):
    if arm in ("stage1b", "stage2", "stage3"):  # the flat rows of stage12/run.py
        rows = [json.loads(l) for l in open(S12 / f"{arm}.jsonl")]
        return sorted([dict(rep=r["replicate"], band=None, upper=None, **{k: r[k] for k in
                       ("estimate", "se", "truth", "curve_var", "pn_d0", "var_d0")}) for r in rows],
                      key=lambda r: r["rep"])
    path = HERE / f"{arm}.jsonl"
    if not path.exists():
        return None
    rows = [json.loads(l) for l in open(path)]
    out = []
    for r in rows:
        cn = dict(r["contrasts"][label]); b = r["bands"][BAND]; u = r["bands"][UPPER]
        out.append(dict(rep=r["replicate"], band=b[4] / b[3], upper=u[4] / u[3] if u[2] else np.nan, **cn))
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
    upper = [r["upper"] for r in rows if r["upper"] is not None]
    return dict(rows=rows, upper=float(np.nanmedian(upper)) if upper else None,
        draws=m, var_R=R.var(ddof=1) / V, mean_R=R.mean() / np.sqrt(V),
        curve=float(np.median(g["curve_var"] / g["var_d0"])),
        band=float(np.median(band)) if band else None,
        se_ratio=se.mean() / np.sqrt(V), se_ratio_99=tuple(np.percentile(boot, [0.5, 99.5])),
        coverage=k / m, coverage_99=(lo, hi))


def checks(x, o):
    c1 = x["var_R"] <= o["var_R"] + 0.02 and abs(x["mean_R"]) <= 0.10
    c2 = None if x["band"] is None else (abs(x["band"] - o["band"]) <= 0.05
                                         and abs(x["upper"] - o["upper"]) <= 0.10)
    c3 = abs(x["curve"] - o["curve"]) <= 0.05
    c4 = x["se_ratio_99"][0] <= 1.0 <= x["se_ratio_99"][1]
    return c1, c2, c3, c4


def branch(x, o, base):
    c1, c2, c3, c4 = checks(x, o)
    if c1 and c2 and c3 and c4:
        return "A (this n)"
    if (x["curve"] - o["curve"] > 0.05) or (x["band"] is not None and (
            x["band"] - o["band"] > 0.05 or x["upper"] - o["upper"] > 0.10)):
        return "B"
    if c2 and x["curve"] < o["curve"] - 0.05:
        return "E"
    # Stage 3 has no band record, so C reads the remainder only (plan, branch C).
    return "C" if x["var_R"] <= (base["var_R"] + o["var_R"]) / 2 else "D"


def show(name, s):
    print(f"{name:8s} draws {s['draws']}  Var(R)/V {s['var_R']:.4f}  mean R/SD {s['mean_R']:+.4f}  "
          f"curve {s['curve']:.4f}  band {s['band'] if s['band'] is None else round(s['band'], 4)}  "
          f"upper {s['upper'] if s['upper'] is None else round(s['upper'], 4)}  "
          f"SE ratio {s['se_ratio']:.4f} (99% {s['se_ratio_99'][0]:.4f}, {s['se_ratio_99'][1]:.4f})  "
          f"coverage {s['coverage']:.4f} (99% {s['coverage_99'][0]:.3f}, {s['coverage_99'][1]:.3f})")


def oracle_ok(o):
    return o["var_R"] <= 0.03 and abs(o["mean_R"]) <= 0.05 and o["se_ratio_99"][0] <= 1.0 <= o["se_ratio_99"][1]


def paired_se_diff(x, o):
    """Median-free paired difference of SE ratios: bootstrap over shared replicates."""
    xr = {r["rep"]: r for r in x["rows"]}; orr = {r["rep"]: r for r in o["rows"]}
    reps = sorted(set(xr) & set(orr))
    def ratio(rows):
        e = np.array([r["estimate"] for r in rows]); s = np.array([r["se"] for r in rows])
        return s.mean() / e.std(ddof=1)
    d = []
    for _ in range(2000):
        i = RNG.integers(0, len(reps), len(reps))
        d.append(ratio([xr[reps[j]] for j in i]) - ratio([orr[reps[j]] for j in i]))
    return ratio([xr[k] for k in reps]) - ratio([orr[k] for k in reps]), tuple(np.percentile(d, [0.5, 99.5]))


def main():
    have = {a: load(a) for a in ("4a", "4b", "4d", "4e", "4f", "4g")}
    s3 = stats(load("stage3")); s2 = stats(load("stage2"))
    show("stage3", s3); show("stage2", s2)
    oracles = {}
    for name in ("4e", "4g"):
        if have[name]:
            oracles[name] = stats(have[name]); show(name, oracles[name])
            if not oracle_ok(oracles[name]):
                raise SystemExit(f"check 0 failed on oracle arm {name}: stop, read nothing")
    if "4e" in oracles:
        c = checks(s3, oracles["4e"])
        print("mutation control (Stage 3 as candidate vs 4e): checks 1,3,4 =", c[0], c[2], c[3],
              "-> PASS" if not (c[0] or c[2] or c[3]) else "-> CONTROL FAILED, stop")
        if c[0] or c[2] or c[3]:
            raise SystemExit(1)
    result = {}
    for arm, oracle, base in (("4a", "4e", s3), ("4d", "4e", s3), ("4f", "4e", s3), ("4b", "4g", s2)):
        if have[arm] and oracle in oracles:
            x, o = stats(have[arm]), oracles[oracle]
            show(arm, x)
            d, ci = paired_se_diff(x, o)
            result[arm] = branch(x, o, base)
            print(f"  {arm} vs {oracle}: checks {checks(x, o)}  branch {result[arm]}  "
                  f"SE ratio minus oracle's {d:+.4f} (99% {ci[0]:+.4f}, {ci[1]:+.4f})")
    c6 = None
    if load("4c"):
        x = stats(load("4c")); show("4c scale", x)
        up = stats(load("4c", "up")); show("4c up", up)
        b = {r["rep"]: r for r in load("stage1b")}; sb = stats(load("stage1b"))
        diff = np.median([r["curve_var"] / r["var_d0"] - b[r["rep"]]["curve_var"] / b[r["rep"]]["var_d0"]
                          for r in x["rows"] if r["rep"] in b])
        c6 = x["var_R"] <= sb["var_R"] + 0.02 and abs(diff) <= 0.05 and up["se_ratio"] >= 0.93
        print(f"  check 6: Var(R)/V {x['var_R']:.4f} vs Stage 1b {sb['var_R']:.4f}; paired curve diff {diff:+.4f}; "
              f"up SE ratio {up['se_ratio']:.4f} -> {'pass' if c6 else 'fail'}")
    if "4a" in result and "4b" in result and c6 is not None:
        ok = result["4a"].startswith("A") and result["4b"].startswith("A") and c6
        print("TARGETED CANDIDATE:", "branch A (4a, 4b and check 6 together)" if ok else
              f"not A (4a {result['4a']}, 4b {result['4b']}, check 6 {c6})")
    if "4f" in result:
        print("FINE BOOSTING CANDIDATE (n = 8,000 only):", result["4f"])


if __name__ == "__main__":
    main()
