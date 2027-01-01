from pathlib import Path
import warnings
import cleverly
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Modifiers
from cleverly.exceptions import DataError

assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
seed = 0x409af8ec734be107d29cb1ff41122355


def fit(d, paired=True):
    design = PointTreatment(outcome="Y", treatment="A", adjustment=("W",), cluster="G")
    target = CausalStudy(d, design=design).identify(ConditionalContrast(Modifiers(["W"])))
    extra = dict(compare="Z", compare_computed_from=["W"]) if paired else {}
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            result = target.assess_score(
                "S", computed_from=["W"], score_kind="external", scale="difference",
                treatment_learner=DummyClassifier(strategy="uniform"),
                outcome_learner=DummyClassifier(strategy="uniform"),
                random_state=409827135, cross_fit=False, **extra)
        except DataError as exc:
            result = str(exc)
    return result, sorted({w.category.__name__ for w in ws})


if __name__ == "__main__":
    w, a, y = np.tile(np.indices((3, 2, 2)).reshape(3, -1), 40)
    s = (w - 1) / 4
    d = pd.DataFrame(dict(W=w, A=a, Y=y, S=s, Z=-s, G=np.arange(len(s)) // 12))
    d = d.iloc[np.random.default_rng(seed).permutation(len(d))].reset_index(drop=True)
    for paired in (True, False):
        r, ws = fit(d, paired)
        print(paired, r if isinstance(r, str) else (r.status, r.span), ws)
