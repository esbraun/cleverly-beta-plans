"""Summarize the route check fits, pooled per law and n over files.

Usage: PYTHONPATH=<cleverly-tmle worktree>:../plan python route_read.py OUT_JSON FILE [FILE ...]

Each FILE is a jsonl of calib_correct_hr.py / route_fit.py records (arms "study" and "param").
Records are grouped by (law, n). Per calibration row and arm it prints the SE ratio (bootstrap
SD over 400 resamples of draws), coverage (binomial SD), SD / efficient SD, mean SE / efficient
SD, bias / SD, and the paired param - study coverage difference; then, per (law, n) and arm, a
row-correlation-aware heterogeneity check: the SE-ratio deviations from 1 are tested jointly with
the bootstrap covariance of the rows (Hotelling-type chi-square on the law's rows), so rows that
share draws are not counted as independent. OUT_JSON receives, per arm and (law, n), each row's
[law, label, SE ratio, coverage, bootstrap SD scaled to 4,000 draws, draws].
"""
import json
import sys
from collections import defaultdict

import numpy as np
from scipy.stats import chi2

import calib_correct_hr as cc
from tests.studies import mediation_static as study


def rows_for(name, n, recs, arm, rng, B=400):
    keep = [r for r in recs if "error" not in r["arms"][arm]]
    R = len(keep)
    P = np.array([r["arms"][arm]["psi"] for r in keep])
    G = np.array([r["arms"][arm]["gram"] for r in keep])
    tr = study.truths(name)
    idx = [rng.integers(0, R, R) for _ in range(B)]
    out = []
    for lab, (kind, c) in cc.rows_of(name).items():
        if kind == "lin":
            c = np.array(c)
            e = P @ c
            var = np.einsum("i,rij,j->r", c, G, c)
            t = tr[lab]
        else:
            i, j = c
            e = np.log(P[:, i] / P[:, j])
            a, b = 1 / P[:, i], -1 / P[:, j]
            var = a ** 2 * G[:, i, i] + b ** 2 * G[:, j, j] + 2 * a * b * G[:, i, j]
            t = np.log(tr[lab])
        s = np.sqrt(var / (n - 1))
        eff = study.EFFICIENCY_BOUNDS[f"{name}_{lab}"] / np.sqrt(n)
        hit = np.abs(e - t) <= 1.96 * s
        bs = np.array([s[k].mean() / e[k].std(ddof=1) for k in idx])
        out.append(dict(label=lab, R=R, ratio=float(s.mean() / e.std(ddof=1)), boot=bs,
                        cov=float(hit.mean()), hit=hit, sdeff=float(e.std(ddof=1) / eff),
                        seeff=float(s.mean() / eff), bias=float((e.mean() - t) / e.std(ddof=1))))
    return out, len(recs) - R


def main():
    out_json, files = sys.argv[1], sys.argv[2:]
    groups = defaultdict(list)
    for f in files:
        for x in open(f):
            if x.strip():
                r = json.loads(x)
                groups[(r["law"], r["n"])].append(r)
    rng = np.random.default_rng(20261202)
    state = {}
    for (name, n), recs in sorted(groups.items()):
        print(f"{name} n={n} draws {len(recs)}")
        per = {}
        for arm in ("study", "param"):
            rows, bad = rows_for(name, n, recs, arm, rng)
            per[arm] = rows
            print(f" arm {arm}: refused {bad}")
            for r in rows:
                sd = r["boot"].std()
                print(f"  {r['label']:8s} SE ratio {r['ratio']:.3f} ({sd:.3f})  cov {r['cov']:.3f} "
                      f"({np.sqrt(r['cov'] * (1 - r['cov']) / r['R']):.3f})  SD/eff {r['sdeff']:.3f}  "
                      f"SE/eff {r['seeff']:.3f}  bias/SD {r['bias']:+.3f}")
                state.setdefault(arm, []).append(
                    [name if n == 2000 else f"{name}{n}", r["label"], r["ratio"], r["cov"],
                     float(sd * np.sqrt(r["R"] / 4000)), r["R"]])
            B = np.array([r["boot"] for r in rows]).T  # B x rows
            d = np.array([r["ratio"] - 1 for r in rows])
            S = np.cov(B, rowvar=False)
            w, V = np.linalg.eigh(S)
            keep = w > 1e-3 * w.max()
            q = float(((V[:, keep].T @ d) ** 2 / w[keep]).sum())
            k = int(keep.sum())
            print(f"  joint SE-ratio test against 1 ({k} independent directions of {len(rows)} rows): "
                  f"chi2 {q:.1f}, p {chi2.sf(q, k):.3f}; naive sum of squares {float((d ** 2 / np.diag(S)).sum()):.1f}")
        a, b = per["study"], per["param"]
        print("  paired param - study coverage: " + ", ".join(
            f"{x['label']} {np.mean(y['hit'].astype(float) - x['hit'].astype(float)):+.3f}"
            for x, y in zip(a, b) if x["R"] == y["R"]))
    json.dump(state, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main()
