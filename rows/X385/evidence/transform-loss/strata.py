import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import TMLE, Rule, Static, decide, frame, LogisticRegression, diff, tree
import pandas as pd
import warnings
from cleverly.inference import Transform
from cleverly.inference.results import transform_estimate

warnings.simplefilter("ignore")
d = frame(True, True)
s = pd.concat([d.assign(S=j) for j in [0, 1]], ignore_index=True)
for data, strata in [(d, None), (s, "S")]:
    r = (
        TMLE(
            interventions=[Static(0), Rule(decide, "r", rule_kind="known")],
            estimands=["ey_regime", "ate_regime"],
            reference="always 0",
            cross_fit=False,
            outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(),
            random_state=987643,
            simultaneous=False,
        )
        .fit(
            data,
            outcome="Y",
            treatment="A",
            covariates=["W", "V"] if not strata else ["W", "V", "S"],
            strata=strata,
        )
        .single()
    )
    for k, e in r.estimates.items():
        print(k, e.inference, e.psi, e._added, e._restored)
        if e.scale == "difference":
            suffix = k.split("0]", 1)[1]
            names = [f"ey_regime[{arm}]" + suffix for arm in ["r", "always 0"]]
            direct = r.contrast(diff, names, gradient=lambda p: [1.0, -1.0])
            print(
                "direct",
                direct.inference,
                "direct x100",
                r.contrast(lambda p: 100 * diff(p), names).inference,
                "nested",
                r.contrast(lambda p: 100 * p[0], [k]).inference,
            )
            if tree == "tmle":
                assert e.inference == direct.inference
            print("ratio on difference", end=" ")
            try:
                print(r.ratio(k, names[1]).inference)
            except ValueError:
                print("ValueError")
