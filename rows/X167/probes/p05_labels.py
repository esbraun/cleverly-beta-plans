"""X167 p05: support label of joint fits against the G68 key and the user guide's claim.

The user guide says the stacked fit "is supported on any cross-fitted survival panel of five
time points with censoring, always or never treat". Fit small stacked and network fits on
panels inside and outside that statement and print each label.

X167_RIDGE=1 swaps the GLM chain for a ridge regression: on this law a GLM chain is
singular under non-constant static plans, also for the shipped LTMLE without the network.
"""
from __future__ import annotations

import warnings

from _common import SMALL, fit_kwargs, simulate

import os

from sklearn.linear_model import Ridge

from cleverly.learners import GLM
from cleverly.learners.torch import TDTransformer
from cleverly.longitudinal import LTMLE

warnings.simplefilter("ignore")


def label(res):
    f = res.to_frame()
    cols = [c for c in f.columns if "support" in c.lower()]
    return "; ".join(f"{c}={sorted(set(map(str, f[c])))}"[:260] for c in cols) or str(list(f.columns))


def fit(regimens, n_nodes, *, censor=True, initial="stack", n=1500):
    frame = simulate(n, n_nodes=n_nodes, seed=4, censor=censor)
    kw = fit_kwargs(n_nodes, censor=censor)
    chain = Ridge(alpha=1.0) if os.environ.get("X167_RIDGE") else GLM()
    extra = {"outcome_learner": chain} if initial == "stack" else {}
    est = LTMLE(
        regimens,
        n_folds=2,
        horizons=(n_nodes,),
        joint_learner=TDTransformer(random_state=0, **SMALL),
        joint_initial=initial,
        random_state=1,
        **extra,
    )
    return est.fit(frame, **kw)


cases = {
    "T5 censored always/never stack (inside)": ({"always": 1, "never": 0}, 5, True),
    "T5 censored static (1,1,1,1,0) vs never": ({"stop": (1, 1, 1, 1, 0), "never": 0}, 5, True),
    "T5 censored (0,0,0,0,1) vs always": ({"late": (0, 0, 0, 0, 1), "always": 1}, 5, True),
    "T5 uncensored always/never": ({"always": 1, "never": 0}, 5, False),
    "T3 censored always/never": ({"always": 1, "never": 0}, 3, True),
    "T6 censored always/never": ({"always": 1, "never": 0}, 6, True),
}
import sys
only = sys.argv[1:]
for name, (regs, nodes, censor) in cases.items():
    if only and not any(o in name for o in only):
        continue
    try:
        print(f"{name}: {label(fit(regs, nodes, censor=censor))}")
    except Exception as err:  # noqa: BLE001
        print(f"{name}: {type(err).__name__}: {str(err)[:200]!r}")
