"""Review 9: how much of S iie's n = 2000 paired reading rests on a few draws (heavy-tailed IC).
Per arm: SE ratio and coverage on all draws, after dropping the k draws with the largest |error|/SD,
the largest |z|, and the SE ratio on halves of the draw range (replicates < and >= 750).
Usage: PYTHONPATH=/home/user/x5r9:../plan python tail_check.py FILE"""
import json
import sys

import numpy as np

import paired_read as pr

recs = [json.loads(x) for x in open(sys.argv[1]) if x.strip()]
name, n = recs[0]["law"], recs[0]["n"]
rep = np.array([r["replicate"] for r in recs])
for arm in ("study", "param"):
    S = pr.series(name, n, recs, arm)
    for lab in ("theta10", "iie", "iie_rr"):
        e, s, t, eff = S[lab]
        err = e - t
        o = np.argsort(-np.abs(err))
        line = []
        for k in (0, 1, 3, 10):
            keep = np.ones(len(e), bool); keep[o[:k]] = False
            line.append(f"drop {k}: {s[keep].mean() / e[keep].std(ddof=1):.3f}/{np.mean(np.abs(err[keep]) <= 1.96 * s[keep]):.3f}")
        h = [f"{s[m].mean() / e[m].std(ddof=1):.3f}" for m in (rep < rep.max() / 2, rep >= rep.max() / 2)]
        print(f"{arm:5s} {lab:7s} " + "; ".join(line) + f"; max |err|/SD {np.abs(err).max() / e.std(ddof=1):.1f}; halves {h[0]} {h[1]}")
