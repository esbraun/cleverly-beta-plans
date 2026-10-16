"""Summarize the SE-fix pilot (pilot.py rows and cf.py rows)."""
import glob
import json
import sys

import numpy as np
from scipy.stats import beta

S = "/home/claude/cleverly-beta-plans/_x39/sefix"
POINTWISE = ["wald", "sandwich", "jackknife_t", "boot_se", "percentile", "basic", "boot_t", "boot_t_sym", "bca"]
BANDS = ["band_rademacher", "band_gauss", "band_supt", "band_supt_bootse", "band_gauss_jk", "wald"]


def cp(k, n, level=0.99):
    a = (1 - level) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi


def load(pattern):
    rows = []
    for f in sorted(glob.glob(pattern)):
        rows += [json.loads(x) for x in open(f)]
    rows.sort(key=lambda r: r["replicate"])
    return rows


def pointwise(rows, focus=None):
    names = rows[0]["names"]
    R = len(rows)
    truth = np.array(rows[0]["truth"])
    psi = np.array([r["psi"] for r in rows])
    sd = psi.std(0, ddof=1)
    print(f"R = {R}; B = {rows[0]['B']}; n = {rows[0]['n']}")
    out = {}
    for j, nm in enumerate(names):
        if focus and nm not in focus:
            continue
        print(f"\n{nm}: truth {truth[j]:.4f}, mean psi {psi[:, j].mean():.4f}, SD {sd[j]:.5f}, "
              f"std bias {(psi[:, j].mean() - truth[j]) / sd[j]:+.3f}")
        se_cols = dict(wald="se", sandwich="se_sw", jackknife_t="se_jk", boot_se="sd_boot")
        wald_w = None
        print(f"  {'method':12s} {'cover':>6s} {'99% CI':>15s} {'below':>6s} {'above':>6s} {'width/W':>7s} {'SE ratio':>8s}")
        for mth in POINTWISE:
            iv = np.array([r["intervals"][mth][j] for r in rows])
            if np.isnan(iv).any():
                continue
            below = (truth[j] < iv[:, 0]).mean()  # estimate too high: truth below the interval
            above = (truth[j] > iv[:, 1]).mean()
            cov = 1 - below - above
            k = int(round(cov * R))
            lo, hi = cp(k, R)
            w = (iv[:, 1] - iv[:, 0]).mean()
            if mth == "wald":
                wald_w = w
            ratio = ""
            if mth in se_cols:
                ratio = f"{np.mean([r[se_cols[mth]][j] for r in rows]) / sd[j]:.3f}"
            print(f"  {mth:12s} {cov:6.4f} [{lo:.3f}, {hi:.3f}] {below:6.4f} {above:6.4f} {w / wald_w:7.3f} {ratio:>8s}")
            out[(nm, mth)] = (cov, lo, hi, below, above, w / wald_w)
    return out


def joint(rows):
    R = len(rows)
    truth = np.array(rows[0]["truth"])
    print(f"\njoint coverage over {len(truth)} estimands (R = {R})")
    for mth in BANDS:
        iv = np.array([r["intervals"][mth] for r in rows])
        ok = ((iv[:, :, 0] <= truth) & (truth <= iv[:, :, 1])).all(1)
        k = int(ok.sum())
        lo, hi = cp(k, R)
        print(f"  {mth:18s} {k / R:.4f} [{lo:.3f}, {hi:.3f}]")
    crit = {k: np.array([r["crit"][k] for r in rows]) for k in rows[0]["crit"]}
    for k, v in crit.items():
        print(f"  critical value {k:12s} mean {v.mean():.4f} sd {v.std():.4f}")
    print(f"  rademacher - gauss: mean {np.mean(crit['rademacher'] - crit['gauss']):+.4f} "
          f"sd {np.std(crit['rademacher'] - crit['gauss']):.4f}")


def diagnostics(rows):
    names = rows[0]["names"]
    print("\nper-replicate IC diagnostics: median [10%, 90%]")
    for j, nm in enumerate(names):
        g = np.array([r["gamma"][j] for r in rows])
        k = np.array([r["kish"][j] for r in rows])
        e = np.array([r["edgeworth"][j] for r in rows])
        a = np.array([r["accel"][j] for r in rows])
        print(f"  {nm:28s} gamma {np.median(g):+7.1f} [{np.quantile(g, .1):+.1f}, {np.quantile(g, .9):+.1f}]"
              f"  kish {np.median(k):6.0f} [{np.quantile(k, .1):.0f}, {np.quantile(k, .9):.0f}]"
              f"  edgeworth {np.median(e):+.4f} [{np.quantile(e, .1):+.4f}, {np.quantile(e, .9):+.4f}]  accel {np.median(a):+.4f}")


def cost(rows):
    keys = rows[0]["cpu"].keys()
    print("\nCPU seconds per replicate (engine, collapsed rows): " +
          ", ".join(f"{k} {np.mean([r['cpu'][k] for r in rows]):.2f}" for k in keys))


def crossfit():
    rows = load(f"{S}/cf.jsonl")
    if not rows:
        return
    R = len(rows)
    truth = np.array(rows[0]["truth"])
    names = ["ey_regimen[low]", "ey_regimen[high]", "ate_regimen[high vs low]"]
    print(f"\ncross-fit arms (cleverly), R = {R}")
    for arm in rows[0]["arms"]:
        psi = np.array([r["arms"][arm]["psi"] for r in rows])
        se = np.array([r["arms"][arm]["se"] for r in rows])
        sef = np.array([r["arms"][arm]["se_fold"] for r in rows])
        cpu = np.mean([r["arms"][arm]["cpu"] for r in rows])
        sd = psi.std(0, ddof=1)
        for j, nm in enumerate(names):
            for lab, s in (("package", se), ("fold", sef)):
                lo, hi = psi[:, j] - 1.959964 * s[:, j], psi[:, j] + 1.959964 * s[:, j]
                below = (truth[j] < lo).mean()
                above = (truth[j] > hi).mean()
                cov = 1 - below - above
                cl, ch = cp(int(round(cov * R)), R)
                print(f"  {arm:8s} {nm:26s} {lab:7s} cover {cov:.4f} [{cl:.3f}, {ch:.3f}] below {below:.4f} above {above:.4f}"
                      f" SE ratio {s[:, j].mean() / sd[j]:.3f} SD {sd[j]:.5f} bias/SD {(psi[:, j].mean() - truth[j]) / sd[j]:+.3f}")
        print(f"  {arm}: CPU {cpu:.2f} s per fit (two plans)")


if __name__ == "__main__":
    for mode in ("band", "switch"):
        rows = load(f"{S}/draws/{mode}*.jsonl")
        if not rows:
            continue
        print(f"\n===== {mode} =====")
        pointwise(rows)
        joint(rows)
        diagnostics(rows)
        cost(rows)
    crossfit()
