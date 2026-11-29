"""Review 9: paired reading of paired_fit.py output (and any route_fit.py jsonl with both arms).

Per S row and arm: SE ratio, coverage, SD/eff, SE/eff; and the paired differences param - study
of the SE ratio (bootstrap over draws, 1,000 resamples, the same resample for both arms) and of
coverage (paired binomial SD).
Usage: PYTHONPATH=/home/user/x5r9:../plan python paired_read.py FILE [FILE ...]"""
import json
import sys
from collections import defaultdict

import numpy as np

import calib_correct_hr as cc
from tests.studies import mediation_static as study


def series(name, n, recs, arm):
    P = np.array([r["arms"][arm]["psi"] for r in recs])
    G = np.array([r["arms"][arm]["gram"] for r in recs])
    tr = study.truths(name)
    out = {}
    for lab, (kind, c) in cc.rows_of(name).items():
        if kind == "lin":
            c = np.array(c)
            e, var, t = P @ c, np.einsum("i,rij,j->r", c, G, c), tr[lab]
        else:
            i, j = c
            e = np.log(P[:, i] / P[:, j])
            a, b = 1 / P[:, i], -1 / P[:, j]
            var = a ** 2 * G[:, i, i] + b ** 2 * G[:, j, j] + 2 * a * b * G[:, i, j]
            t = np.log(tr[lab])
        s = np.sqrt(var / (n - 1))
        out[lab] = (e, s, t, study.EFFICIENCY_BOUNDS[f"{name}_{lab}"] / np.sqrt(n))
    return out


def main():
    groups = defaultdict(list)
    for f in sys.argv[1:]:
        for x in open(f):
            if x.strip():
                r = json.loads(x)
                if all("error" not in r["arms"][a] for a in ("study", "param")):
                    groups[(r["law"], r["n"])].append(r)
    rng = np.random.default_rng(909)
    for (name, n), recs in sorted(groups.items()):
        R = len(recs)
        A, B = series(name, n, recs, "study"), series(name, n, recs, "param")
        idx = [rng.integers(0, R, R) for _ in range(1000)]
        print(f"{name} n={n} paired draws {R}")
        print("  row      | study: SE ratio, cov, SD/eff, SE/eff | param: SE ratio, cov, SD/eff, SE/eff | "
              "param - study: SE ratio (boot SD), coverage (paired SD)")
        for lab in A:
            (ea, sa, t, eff), (eb, sb, _, _) = A[lab], B[lab]
            ra, rb = sa.mean() / ea.std(ddof=1), sb.mean() / eb.std(ddof=1)
            d = np.array([sb[k].mean() / eb[k].std(ddof=1) - sa[k].mean() / ea[k].std(ddof=1) for k in idx])
            ha, hb = np.abs(ea - t) <= 1.96 * sa, np.abs(eb - t) <= 1.96 * sb
            dh = hb.astype(float) - ha.astype(float)
            print(f"  {lab:8s} | {ra:.3f} {ha.mean():.3f} {ea.std(ddof=1) / eff:.3f} {sa.mean() / eff:.3f} | "
                  f"{rb:.3f} {hb.mean():.3f} {eb.std(ddof=1) / eff:.3f} {sb.mean() / eff:.3f} | "
                  f"{rb - ra:+.3f} ({d.std():.3f}), {dh.mean():+.4f} ({dh.std(ddof=1) / np.sqrt(R):.4f})")


if __name__ == "__main__":
    main()
