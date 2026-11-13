"""X6 (a) exploratory diagnostic, part 2: where the cross-fitted early-time excess variance comes from.

Same draws as x6_early_diag.py (seeds SeedSequence((20261113, 6, r))).  Each draw is fitted three
more ways: cross-fitted on 10 folds with the true Cox model ("interaction") as the only cause
hazard (no selection), in sample with the default libraries, and cross-fitted on 5 folds.  Each
fit records the IC and model-based standard errors (x6_early_diag.model_based).

Usage: python x6_variant_diag.py <first> <last> <out.csv>
"""
import os
import sys
import warnings

sys.path.insert(0, "<scratch>")
import x6_early_diag as base  # sets the thread variables and patches the walk

import numpy as np
import pandas as pd

from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard
from tests.studies import continuous_survival_law as law

VARIANTS = {
    "cf10_true_hazard": dict(cross_fit=True, n_folds=10, hazard_library=(CoxHazard("interaction"),)),
    "fs_default": dict(cross_fit=False),
    "cf5_default": dict(cross_fit=True, n_folds=5),
}


def one_draw(r):
    seed = int(np.random.SeedSequence((20261113, 6, r)).generate_state(1)[0])
    frame = law.sample(1_000, seed)
    rows = []
    K, J = len(law.TIMES), 2
    for variant, settings in VARIANTS.items():
        subject = ContinuousSurvivalTMLE(law.TIMES, arms=law.ARMS, reference=law.REFERENCE,
                                         causes=law.CAUSES, learner_folds=5, simultaneous=False,
                                         random_state=0, **settings)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                res = subject.fit(frame, time="time", event="event", treatment="Z",
                                  baseline=list(law.BASELINE))
            except Exception as error:
                rows.append({"draw": r, "variant": variant, "error": type(error).__name__})
                continue
        problem, result = base.CAPTURED["problem"], base.CAPTURED["result"]
        for ci, (code, cause) in enumerate(law.CAUSES.items()):
            for k, t in enumerate(law.TIMES[:2]):
                m_k = int(problem.target_index[k])
                parts = {a: base.model_based(problem, result, a, ci, m_k) for a in (0, 1)}
                for arm, a in list(law.ARMS.items()) + [("rd", None)]:
                    if a is None:
                        name = law.difference_name(cause, t)
                        plug = parts[1][0] - parts[0][0]
                        mart = parts[1][1].mean() + parts[0][1].mean()
                    else:
                        name = law.level_name(arm, cause, t)
                        plug, mart = parts[a][0], parts[a][1].mean()
                    var = float(np.mean((plug - plug.mean()) ** 2)) + float(mart)
                    rows.append({"draw": r, "variant": variant, "estimand": name,
                                 "truth": law.TRUTH[name], "estimate": res[name].psi,
                                 "se_ic": res[name].std_error, "se_mb": float(np.sqrt(var / 1_000)),
                                 "error": ""})
    return rows


if __name__ == "__main__":
    first, last, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    header = not os.path.exists(out)
    for r in range(first, last):
        pd.DataFrame(one_draw(r)).to_csv(out, mode="a", header=header, index=False)
        header = False
