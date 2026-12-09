"""R14 follow-up: on a keep_fits=False result, the diagnostics and sensitivity accessors return
a facade (p06 saw no refusal on attribute access); each operation must refuse."""

import warnings

from _common import exposures_frame, tmle
from cleverly import rank_exposures

warnings.simplefilter("ignore")
f = exposures_frame(n=600, m=3, seed=4, effects=[0.3, 0.0, 0.1])
KW = dict(outcome="Y", candidates=("X0", "X1", "X2"), covariates=("W1", "W2"))
for keep in (True, False):
    r = rank_exposures(f, estimator=tmle(cross_fit=False), keep_fits=keep, **KW)
    calls = {
        "diagnostics.support()": lambda: r.diagnostics.support(),
        "diagnostics.score_equations()": lambda: r.diagnostics.score_equations(),
        "diagnostics.nuisance_models()": lambda: r.diagnostics.nuisance_models(),
        "sensitivity.evalue()": lambda: r.sensitivity.evalue(),
        "validate()": lambda: r.validate(),
        "replayability": lambda: r.replayability,
    }
    for name, call in calls.items():
        try:
            out = call()
            res = f"ok {repr(out)[:60]}"
        except Exception as e:  # noqa: BLE001
            res = f"{type(e).__name__}: {str(e)[:110]}"
        print(f"keep_fits={keep} {name}: {res}")
