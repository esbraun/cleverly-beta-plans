"""X173-F6 analysis: the declared readouts of rows/X173/fixes/F6/plan.md section 5.

Usage: python -I f6_analyze.py OUTDIR   (reads OUTDIR/f6_<CELL>.jsonl, prints Markdown tables,
writes OUTDIR/f6_summary.json)
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

BOOT_SEED = 174_900_001
BOOT = 2000
Z = 1.959963984540054


def wilson(k, n):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (c - h, c + h)


def log_ratio_and_var(values, se):
    """Log SE ratio of one run and its delta-method variance, as band_readings computes it."""
    psi = np.asarray(values, float)
    s = np.asarray(se, float)
    r = psi.size
    m = s.mean()
    d2 = (psi - psi.mean()) ** 2
    v = d2.mean()
    influence = (s - m) / m - (d2 - v) / (2.0 * v)
    return math.log(m / psi.std(ddof=1)), float(influence.var(ddof=1)) / r


def cell(path):
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    n = len(rows)
    fails = sum(r["passed"] is False for r in rows)
    out = {"cell": path.stem[3:], "runs": n, "fail": fails, "rate": fails / n, "wilson": wilson(fails, n)}
    for name in ("bias", "se_ratio", "coverage"):
        k = sum(any(b["name"] == name and not b["inside"] for b in r["readings"]) for r in rows)
        out[f"fail_{name}"] = k
    lr, wv = zip(*(log_ratio_and_var(r["values"], r["se"]) for r in rows))
    lr, wv = np.array(lr), np.array(wv)

    def decompose(idx):
        total = float(np.var(lr[idx], ddof=1))
        within = float(np.mean(wv[idx]))
        return total, within, total - within

    total, within, between = decompose(np.arange(n))
    rng = np.random.default_rng(BOOT_SEED)
    boot = np.array([decompose(rng.integers(0, n, n))[2] for _ in range(BOOT)])
    out.update(
        log_ratio_mean=float(lr.mean()),
        var_total=total,
        var_within=within,
        var_between=between,
        sd_between=math.copysign(math.sqrt(abs(between)), between),
        var_between_ci=(float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))),
        z_var=float(np.var((lr - lr.mean()) / np.sqrt(wv), ddof=1)),
    )
    # Check that the offline interval reproduces the recorded se_ratio reading (plan 5.1).
    worst = 0.0
    for r, a, v in zip(rows, lr, wv):
        rec = next(b for b in r["readings"] if b["name"] == "se_ratio")
        mine = (math.exp(a), math.exp(a - Z * math.sqrt(v)), math.exp(a + Z * math.sqrt(v)))
        worst = max(worst, *(abs(x - y) for x, y in zip(mine, (rec["est"], rec["lo"], rec["hi"]))))
    out["max_abs_diff_recorded"] = worst
    # Mutation control (plan 4.3): every reported SE times 0.85, recomputed offline.
    low = 0
    for r in rows:
        a, v = log_ratio_and_var(r["values"], [0.85 * x for x in r["se"]])
        lo, hi = math.exp(a - Z * math.sqrt(v)), math.exp(a + Z * math.sqrt(v))
        low += not (0.85 <= lo and hi <= 1.15)
    out["mutation_se_fail_share"] = low / n
    return out


def main():
    d = Path(sys.argv[1])
    cells = [cell(p) for p in sorted(d.glob("f6_*.jsonl"))]
    print("| cell | runs | fails | rate | Wilson 95% | bias | se_ratio | coverage | sd between (log) | z var |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in cells:
        lo, hi = c["wilson"]
        print(f"| {c['cell']} | {c['runs']} | {c['fail']} | {c['rate']:.3f} | {lo:.3f} to {hi:.3f} | "
              f"{c['fail_bias']} | {c['fail_se_ratio']} | {c['fail_coverage']} | {c['sd_between']:.4f} | "
              f"{c['z_var']:.2f} |")
    (d / "f6_summary.json").write_text(json.dumps(cells, indent=1))


if __name__ == "__main__":
    main()
