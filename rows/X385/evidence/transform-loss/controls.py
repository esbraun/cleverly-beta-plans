"""Compare stored levels and differences in stratified fits and controls."""

import hashlib
import json
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "merge-352-reading"))
from matrix import TMLE, Rule, Static, decide, frame, LogisticRegression, digest, tree, loads, dumps

for hit in [True, False]:
    d = frame(hit, True)
    s = pd.concat([d.assign(S=j) for j in [0, 1]], ignore_index=True)
    for data, strata in [(d, None), (s, "S")]:
        with warnings.catch_warnings(record=True) as messages:
            warnings.simplefilter("always")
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
            saved = loads(dumps(r))
            for name, e in r.estimates.items():
                if hit and e.scale == "difference" and "[S=" in name:
                    continue  # The two defective embedded estimates are in strata.py.
                assert digest(e) == digest(saved[name])
                print(json.dumps([hit, strata, name, digest(e)]))
            notes = [(w.category.__name__, str(w.message)) for w in messages]
            print("warnings", len(notes), hashlib.sha256(json.dumps(notes).encode()).hexdigest())
