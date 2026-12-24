"""The sizing rule of plan 5.1 on the pilot's fits: the predictive miss of every gate at the declared sizes.

usage: PYTHONPATH=<cleverly-tmle checkout> python sizing.py PILOTDIR [KEPT_SITE KEPT_ROW]

A coverage gate at size N is a beta-binomial of the pilot's hits (Jeffreys), so the pilot's own error is in it. The
SE ratio and the jump take a normal predictive of the log ratio, with the bootstrap SD of the pilot's reading.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from tests.studies import clustered_arm_reference as study

folder = Path(sys.argv[1])
sizes = {c.name: c.kept for c in study.CELLS.values()}
if len(sys.argv) > 2:
    sizes = {n: int(sys.argv[2]) if study.CELLS[n].by_cluster else int(sys.argv[3]) for n in sizes}
Z = stats.norm.ppf(.995)
rng = np.random.default_rng(313)


def tail(size, hits, trials, bound, side):
    """P(the exact 99% interval of `size` fits clears `bound`), predictive."""
    k = np.arange(size + 1)
    if side == "low":
        end = stats.beta.ppf(.005, k, size - k + 1); end[0] = 0; ok = end >= bound
    else:
        end = stats.beta.ppf(.995, k + 1, size - k); end[-1] = 1; ok = end <= bound
    return float(stats.betabinom.pmf(k, size, hits + .5, trials - hits + .5)[ok].sum())


def ratio(estimate, se, size):
    e, v, n = estimate - estimate.mean(), se ** 2, len(se)
    point = np.log(np.sqrt(v.mean() / e.var()))
    draws = [np.log(np.sqrt(v[i].mean() / e[i].var())) for i in (rng.integers(0, n, n) for _ in range(400))]
    return point, np.std(draws), np.std(draws) * np.sqrt(n / size)


def normal(point, own, wide, low, high):
    """P(point-hat +- Z own lies in [low, high]) under a predictive SD of both errors."""
    sd = np.hypot(own, wide)
    return max(stats.norm.cdf((high - Z * own - point) / sd) - stats.norm.cdf((low + Z * own - point) / sd), 0)


def median_log(a, b, share):
    d = [np.log(np.median(rng.choice(a, len(a))) / np.median(rng.choice(b, len(b)))) for _ in range(400)]
    return np.log(np.median(a) / np.median(b)), np.std(d), np.std(d) * np.sqrt(share)


miss, control = [], []
for cell in study.CELLS.values():
    if not cell.gated:
        continue
    files = sorted(folder.glob(f"{cell.name}-*.parquet"))
    rows = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    groups = dict(tuple(rows.groupby("cell", sort=False)))
    attempts = int(groups[study.property_cell(cell.name, "ate")]["fit_attempts"].sum())
    kept = len(groups[study.property_cell(cell.name, "ate")]); size = sizes[cell.name]
    print(f"== {cell.name}: {kept} kept of {attempts} attempts (lost {1 - kept / attempts:.4f}), declared {size}")
    trials = round(size * attempts / kept)
    for estimate, reading in study.readings_of(cell):
        g = groups[study.property_cell(cell.name, estimate, reading)]
        hit, count = g["covered"].to_numpy(), g["count"].to_numpy()
        point, wide, own = ratio(g["estimate"].to_numpy(), g["std_error"].to_numpy(), size)
        lo, hi = np.log(study.SE_RATIO_BAND)
        out = {"coverage_low": tail(trials, hit.sum(), attempts, study.COVERAGE_LOW, "low"),
               "coverage_high": tail(trials, hit.sum(), attempts, study.COVERAGE_HIGH, "high"),
               "se_ratio": normal(point, own, wide, lo, hi)}
        text = f"cov {hit.sum() / attempts:.4f} SE/SD {np.exp(point):.3f}"
        if cell.by_cluster:
            for gate, bounds in (("below", study.BELOW), ("above", study.ABOVE)):
                m = study.within(count, bounds)
                out[gate] = tail(round(size * m.mean()), hit[m].sum(), m.sum(), study.COVERAGE_LOW, "low")
                text += f" {gate} {hit[m].mean():.4f} ({m.mean():.3f} of fits)"
            a, b = (g["widening"].to_numpy()[study.within(count, x)] for x in study.JUMP_BINS)
            jp, jw, jo = median_log(a, b, kept / size)
            out["jump"] = stats.norm.cdf((np.log(study.JUMP_LIMIT) - Z * jo - jp) / np.hypot(jo, jw))
            text += f" jump {np.exp(jp):.3f}"
        if reading == study.SHIPPED:
            shown = {k: round(1 - v, 5) for k, v in out.items() if 1 - v > 5e-6}
            miss += [(cell.name, estimate, k, 1 - v) for k, v in out.items()]
            wrong = int((g["labelled"] != ((g["row_floor"] == 1) | (g["count_floor"] == 1))).sum())
            text += f" labels {g['labelled'].mean():.3f} wrong {wrong} outranked {g['outranked'].mean():.3f}"
        else:
            fails = study.FAILS[reading] if study.role_of(cell, estimate, reading) == "control" else ()
            names = [f.replace("_ratio_low", "_ratio").replace("_ratio_high", "_ratio") for f in fails]
            shown = {f"passes {k}": f"{out[k]:.1e}" for k in names}
            control += [(cell.name, estimate, reading, k, out[k]) for k in names]
        print(f"{cell.name:10s} {estimate:4s} {reading:9s} {text} | {shown}", flush=True)
red = ("site24", "att", "below")
rest = [m for m in miss if m[:3] != red]
print(f"\nmisses without the expected red: {sum(m[3] for m in rest):.4f} (rule: at most 0.10)")
print("largest:", [(*m[:3], round(m[3], 4)) for m in sorted(rest, key=lambda m: -m[3])[:12]])
print("expected red passes with probability", [round(1 - m[3], 4) for m in miss if m[:3] == red])
print("controls that pass their gate, summed:", f"{sum(c[4] for c in control):.2e}", [c for c in control if c[4] > 1e-4])
