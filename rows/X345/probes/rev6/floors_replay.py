"""Intervals that the rule of 2.2a newly withholds at and above the committed few-cluster floors.

usage: floors_replay.py FAMILY DESIGN DRAWS SECONDS   (cwd: a cleverly-tmle checkout on PYTHONPATH)

Reads the first DRAWS property draws of each size law at the design's floors of the rule and
stochastic kinds and at later counts, until no kind loses 2% or SECONDS have passed.
"""

import collections
import json
import sys
import time
import warnings

import cleverly.longitudinal.estimator as E
import level_rule as L
from cleverly import _longitudinal_floors as F
from tests.studies import few_cluster_longitudinal_designs as S

warnings.filterwarnings("ignore")
law = S.law
old = E._judge_unseen_means
NOW = {}


def judge(data, estimates, contributors, support_of, scaler):
    done = old(data, estimates, contributors, support_of, scaler)
    NOW.update({k: v[0] for k, v in L.decide(data, done, contributors, scaler, True).items()
                if done[k].supplies_inference})
    return done


E._judge_unseen_means = judge
family, name, draws, seconds = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
design = law.DESIGNS_BY_NAME[name]
k, lev, cens, out = name.split("_")
key = (int(k[1:]), int(lev[1:]), cens, out)
floors = dict(zip(F.CATEGORICAL_KINDS, next(f for a, d, f in F.FLOORS if (a, d) == (family, key))))
for a, d, kind, up in F.ENTRY_RAISES:
    if (a, d) == (family, key):
        floors[kind] = up
kinds = {x: floors[x] for x in ("rule_mean", "rule_contrast", "stochastic_mean", "stochastic_contrast")}
live = sorted({v for v in kinds.values() if v < 40})
ladder = [j for j in S.LADDERS[family] if live and j >= live[0]]
start = time.time()


def kind_of(est):
    body = est.split("[")[1].split(" @")[0].rstrip("]")
    contrast = " vs " in body
    who = body.split(" vs ")[0]
    for r in design.regimens if hasattr(design, "regimens") else law.regimens(design):
        if r.name == who:
            c = S._class(r)
            return f"{c}_contrast" if contrast else f"{c}_mean"
    return "?"


print(json.dumps([family, name, kinds]))
clean = 0
picks = [j for j in ladder if j in live or j in (10, 15, 20, 30)]
for j in picks:
    lost = collections.defaultdict(float)
    for sizes in S.SIZE_LAWS:
        for mech in ("known", "estimated"):
            count, n = collections.Counter(), 0
            for r in range(draws):
                frame = law.draw(design, j, sizes, S.draw_seed(name, sizes, j, r, "property"), latent="scaled")
                NOW.clear()
                try:
                    S.fit_draw(design, frame, j, *S.FITS[f"{family}_{mech}"])
                except Exception:
                    continue
                n += 1
                for est, verdict in NOW.items():
                    count[est] += verdict == "withheld"
            for est, c in count.items():
                kd = kind_of(est)
                lost[kd] = max(lost[kd], c / max(n, 1))
    share = {kd: round(v, 3) for kd, v in lost.items() if kd in kinds and kinds[kd] <= j}
    print(json.dumps([family, name, j, "largest new share, kinds at or above their floor", share,
                      round(time.time() - start)]), flush=True)
    clean = clean + 1 if max(share.values(), default=0) < 0.02 and all(v <= j or v >= 40 for v in kinds.values()) else 0
    if clean == 2 or time.time() - start > seconds:
        break
