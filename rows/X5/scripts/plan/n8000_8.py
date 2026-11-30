"""Plan rev 8.1 (review 8 major 1): law S calibration rows at n = 8000 under the weighted submodel.

Fits:     PYTHONPATH=<cleverly-tmle> python ../diag1-review/remedy.py OUT S 8000 R 0 4 study STREAM
          with STREAM x5s-review-n8000 (replicates 0-399, the draws of `onestep_n8000.txt`) and
          x5s-diag-n8000 (replicates 0-599, the draws of `diag1/n8000.txt`); study learners.
Summary:  PYTHONPATH=<cleverly-tmle> python n8000_8.py OUT [OUT ...]

Prints, per calibration row of law S (the three blocks, the three effects, and the three ratio
rows on the log scale) and per variant (tmle = the shipped pooled submodel at 875a173, wtd = the
weighted per-block submodel of plan 2.3, onestep = [1]'s estimator (11) on the same fits): the SE
ratio with its bootstrap SD, the coverage with its binomial SD, mean SE / efficient SD, SD /
efficient SD, and the paired wtd - tmle change in SE ratio and coverage with bootstrap SDs. Each
file is summarized alone and then pooled, and the pooled weighted state is written to
s8000_state.json for ready_predict8.py; the bootstrap SD is also given as c = SD^2 * R, the
quantity 5.1 sizes R from.
"""
import json
import sys

import numpy as np

from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study

ROWS = {"theta11": ("lin", [1, 0, 0.0]), "theta10": ("lin", [0, 1, 0.0]),
        "theta00": ("lin", [0, 0, 1.0]), "ide": ("lin", [0, 1, -1.0]),
        "iie": ("lin", [1, -1, 0.0]), "ite": ("lin", [1, 0, -1.0])}
ROWS.update({k: ("log", v) for k, v in law.RATIOS.items()})
VARS = ("tmle", "wtd", "onestep")


def load(paths):
    recs = []
    for p in paths:
        recs += [json.loads(x) for x in open(p) if x.strip()]
    return [r for r in recs if "error" not in r["arms"]["study"]], \
        sum("error" in r["arms"]["study"] for r in recs)


def series(recs, v, kind, c, n):
    P = np.array([r["arms"]["study"][v]["psi"] for r in recs])
    G = np.array([r["arms"]["study"][v]["gram"] for r in recs])
    if kind == "lin":
        c = np.array(c)
        e = P @ c
        var = np.einsum("i,rij,j->r", c, G, c)
    else:
        i, j = c
        e = np.log(P[:, i] / P[:, j])
        a, b = 1 / P[:, i], -1 / P[:, j]
        var = a ** 2 * G[:, i, i] + b ** 2 * G[:, j, j] + 2 * a * b * G[:, i, j]
    return e, np.sqrt(var / (n - 1))


def summarize(paths, label):
    recs, bad = load(paths)
    n = recs[0]["n"]
    tr = study.truths("S")
    rng = np.random.default_rng(8000)
    R = len(recs)
    print(f"{label}: S n={n} draws {R} errors {bad}")
    state = {}
    for lab, (kind, c) in ROWS.items():
        t = tr[lab] if kind == "lin" else np.log(tr[lab])
        eff = study.EFFICIENCY_BOUNDS[f"S_{lab}"] / np.sqrt(n)
        out, data = [], {}
        for v in VARS:
            e, s = series(recs, v, kind, c, n)
            data[v] = (e, s)
            sd = e.std(ddof=1)
            boot = [s[k].mean() / e[k].std(ddof=1)
                    for k in (rng.integers(0, R, R) for _ in range(400))]
            cov = np.mean(np.abs(e - t) <= 1.96 * s)
            out.append(f"{v} {s.mean() / sd:.3f}({np.std(boot):.3f}, c {np.var(boot) * R:.2f}) "
                       f"cov {cov:.3f}({np.sqrt(cov * (1 - cov) / R):.3f}) "
                       f"SE/eff {s.mean() / eff:.3f} SD/eff {sd / eff:.3f}")
        (e0, s0), (e1, s1) = data["tmle"], data["wtd"]
        wb = [s1[k].mean() / e1[k].std(ddof=1) for k in (rng.integers(0, R, R) for _ in range(400))]
        state[lab] = {"se_ratio": float(s1.mean() / e1.std(ddof=1)), "bootstrap_sd": float(np.std(wb)),
                      "coverage": float(np.mean(np.abs(e1 - t) <= 1.96 * s1)), "draws": R}
        c0 = (np.abs(e0 - t) <= 1.96 * s0).astype(float)
        c1 = (np.abs(e1 - t) <= 1.96 * s1).astype(float)

        def dse(k):
            return s1[k].mean() / e1[k].std(ddof=1) - s0[k].mean() / e0[k].std(ddof=1)

        bs = np.std([dse(rng.integers(0, R, R)) for _ in range(400)])
        dc = (c1 - c0).mean()
        print(f"  {lab:8s} " + " | ".join(out)
              + f" | paired wtd-tmle SE ratio {dse(np.arange(R)):+.3f}({bs:.3f}) "
              f"cov {dc:+.4f}({(c1 - c0).std(ddof=1) / np.sqrt(R):.4f})")
    return state


if __name__ == "__main__":
    files = sys.argv[1:]
    if len(files) > 1:
        for f in files:
            summarize([f], f.rsplit("/", 1)[-1])
    state = summarize(files, "pooled") if len(files) > 1 else summarize(files, files[0])
    with open("s8000_state.json", "w") as h:  # the weighted pooled state read by ready_predict8.py
        json.dump(state, h, indent=1)
