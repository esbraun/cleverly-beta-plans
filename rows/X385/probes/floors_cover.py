"""Coverage of today's interval on the draws that the rule of 2.2a withholds or labels.

usage: floors_cover.py FIT DESIGN J SHARD DRAWS   (cwd: a cleverly-tmle checkout on PYTHONPATH)

Property draws of few-cluster-longitudinal-designs, both size laws, rule and adverse regimens.
"""

import json
import sys
import warnings

import cleverly.longitudinal.estimator as E
import level_rule as L
from tests.studies import few_cluster_longitudinal_designs as S

warnings.filterwarnings("ignore")
law = S.law
old = E._judge_unseen_means
NOW = {}


def judge(data, estimates, contributors, support_of, scaler):
    done = old(data, estimates, contributors, support_of, scaler)
    NOW.update(L.decide(data, done, contributors, scaler, True))
    return done


E._judge_unseen_means = judge
fit, name, j, shard, draws = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
design = law.DESIGNS_BY_NAME[name]
truth = S.estimand_truths(name)
for sizes in S.SIZE_LAWS:
    for r in range(shard, draws, 4):
        frame = law.draw(design, j, sizes, S.draw_seed(name, sizes, j, r, "property"), latent="scaled")
        NOW.clear()
        try:
            result, _ = S.fit_draw(design, frame, j, *S.FITS[fit])
        except Exception:
            continue
        for est in result.estimates:
            who = est.split("[")[1]
            if est not in truth or not who.startswith(("rule", "adverse")) or "vs always" in who:
                continue
            e = result.estimates[est]
            low, high = e.plugin_interval
            row = NOW.get(est, ("none", 0.0, 0.0, 1.0))
            print(json.dumps([est, sizes, r, bool(e.supplies_inference), row[0], round(row[1], 4), round(row[2], 4),
                              round(row[3], 3), bool(low <= truth[est] <= high)]), flush=True)
