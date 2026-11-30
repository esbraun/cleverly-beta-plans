"""Plan rev 5 (review 4 M2, m1): the learned rule on the anti-aligned rule laws, and its follow share.

Laws: rev 4's strong rule law (4 a W1, c = -4, m = 8) and rev 5's anti-aligned strong rule law
(-4 a W1, c = -4, m = 8), each with equal (10 rows) and unequal (2 to 18) sizes, V in the
propensity with 0.8 and in the outcome with 0.5 V. Fits and learners as probe_learned_rule.py
(in-sample known and stacked estimated; the declared interacted outcome learner and, on the
anti-aligned law, the main-terms mutation). Per cell: the rev 5 pilot witness of plan test 13
(treated share in (0.05, 0.95) on at least 0.90 of draws, median in [0.25, 0.75], constant rules on
at most 0.05 of draws; an SE of 0 is reported, and counts as withheld in the study), the share of
draws with an ate_learned_rule SE of 0, and the quantiles of the realized rule's follow share
(the mean over rows of 1{A_i = d_n(W_i)}, with d_n the rule each row received). Last line: the
rev 5 planning bound for the learned-rule kinds, the largest over the probed counts of the smallest
per-(law, configuration) 5th percentile of that follow share.

Run from a git archive of cleverly-tmle 69f2ff1e7 with PYTHONPATH=src:. OMP_NUM_THREADS=1, one
process: python probe_learned_rule_rev5.py 100. Output: probe_learned_rule_rev5.txt.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import probe_learned_rule as base  # draw, fit (the rev 4 probe's laws, fits and learners)

C, M = -4.0, 8.0


def realized(result):
    values = np.asarray(result.nuisance.regimes.values[:, :, 0])
    return np.argmax(values, axis=1).astype(float)


def cell(law, config, kind, J, R, terms, tag):
    equal = law.startswith("equal")
    shares, follows, ses, lost = [], [], [], 0
    for r in range(R):
        frame = base.draw(J, np.random.default_rng([2026_1130, 5, tag, int(equal), J, r]), equal, *terms)
        try:
            res = base.fit(config, frame, J, kind)
        except Exception:
            lost += 1
            continue
        d = realized(res)
        shares.append(float(d.mean()))
        follows.append(float(np.mean(frame["A"].to_numpy() == d)))
        ses.append(min(float(e.variance) ** 0.5 for k, e in res.estimates.items() if k.startswith("ate_learned_rule")))
    shares, follows, ses = map(np.array, (shares, follows, ses))
    inside = float(np.mean((shares > 0.05) & (shares < 0.95)))
    median = float(np.median(shares))
    constant = float(np.mean((shares == 0) | (shares == 1)))
    zero_se = float(np.mean(ses == 0))
    declared = inside >= 0.90 and 0.25 <= median <= 0.75 and constant <= 0.05
    fq = np.round(np.quantile(follows, [0.05, 0.5, 0.95]), 3).tolist()
    print(f"{law:16s} J={J:<3d} {config:18s} {kind:10s} draws {len(shares)} lost {lost}  in (0.05, 0.95) {inside:.2f}"
          f"  median {median:.3f}  constant {constant:.2f}  SE 0 {zero_se:.2f}  witness {'pass' if declared else 'FAIL'}"
          f"  follow share q05/q50/q95 {fq}", flush=True)
    return float(np.quantile(follows, 0.05)) if kind == "interacted" else None


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    t0 = time.process_time()
    rule = (0.0, 4.0, 0.0, C, M)
    anti = (0.0, -4.0, 0.0, C, M)
    q05 = {}
    for name, terms, tag, kinds in (("rule", rule, 1, ("interacted",)), ("ruleanti", anti, 2, ("interacted", "main"))):
        print(f"-- {name} law: treatment terms {terms[1]:+.0f} a W1, c={C} m={M}; {R} draws per cell (half at 39)")
        for J in (6, 10, 39):
            for law in ("equal10", "unequal"):
                for config in ("in_sample_known", "stacked_estimated"):
                    for kind in kinds:
                        q = cell(f"{law}_{name}", config, kind, J, R if J < 39 else R // 2, terms, tag)
                        if q is not None:
                            q05.setdefault(J, []).append(q)
    bound = max(min(v) for v in q05.values())
    print("smallest 5th percentile of the learned rule's follow share by count: "
          + ", ".join(f"J{J} {min(v):.3f}" for J, v in q05.items()) + f"; planning bound {bound:.3f}")
    print(f"cpu {time.process_time() - t0:.1f} s")
