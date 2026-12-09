"""X160-F2 review-1 M2: what in a kept rank_exposures fit holds an n x k array or a CausalData.

Walks every attribute reachable from one kept fit (dataclass fields, dicts, sequences,
__dict__/__slots__, else gc.get_referents) and prints each ndarray with shape[0] == n and
shape[1] >= 2 other than fit.data.covariates, and each CausalData other than fit.data.
Run against cleverly-tmle 6547af18, from /tmp, with its tests importable:

    cd /tmp && /home/user/cleverly-tmle/.venv/bin/python -I p23_kept_fit_reference_walk.py
"""

import gc
import sys
import types
import warnings

import numpy as np

sys.path[:0] = ["/home/user/cleverly-tmle", "/home/user/cleverly-tmle/tests/unit"]
warnings.simplefilter("ignore")

from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402
from test_rank_exposures_retention import FIXTURES, _estimator, _frame, _run  # noqa: E402

from cleverly.data import CausalData  # noqa: E402
from cleverly.estimators import CTMLE, DRTMLE  # noqa: E402

SKIP = (type, types.ModuleType, types.FunctionType, types.BuiltinFunctionType,
        types.MethodType, types.CodeType, types.FrameType)


def walk(root, n):
    seen, stack, hits = set(), [(root, "fit")], []
    while stack:
        obj, path = stack.pop()
        if id(obj) in seen or isinstance(obj, SKIP):
            continue
        seen.add(id(obj))
        if isinstance(obj, np.ndarray):
            if obj.ndim >= 2 and obj.shape[0] == n and obj.shape[1] >= 2 and path != "fit.data.covariates":
                hits.append((path, obj.shape))
            continue
        if isinstance(obj, CausalData) and path != "fit.data":
            hits.append((path + " [CausalData]", obj.covariates.shape))
        if isinstance(obj, dict):
            stack.extend((v, f"{path}[{k!r}]") for k, v in obj.items())
        elif isinstance(obj, (list, tuple)):
            stack.extend((v, f"{path}[{i}]") for i, v in enumerate(obj))
        elif hasattr(obj, "__dict__") or hasattr(type(obj), "__slots__"):
            stack.extend((v, f"{path}.{k}") for k, v in getattr(obj, "__dict__", {}).items())
            for s in getattr(type(obj), "__slots__", ()):
                if hasattr(obj, s):
                    stack.append((getattr(obj, s), f"{path}.{s}"))
        else:
            stack.extend((r, f"{path}<ref>") for r in gc.get_referents(obj))
    return sorted(hits)


def report(name, frame, rows=None, **extra):
    try:
        fit = _run(frame, keep_fits=True, **extra).kept_fits["X1"]
    except Exception as error:  # noqa: BLE001
        print(f"{name}: refused by rank_exposures: {type(error).__name__}")
        return
    print(f"{name}: design {fit.data.covariates.shape}")
    for path, shape in walk(fit, int(fit.data.n) if rows is None else rows):
        print(f"    {path} {shape}")


LEARNERS = {"outcome_learner": LinearRegression(), "treatment_learner": LogisticRegression(max_iter=1000)}
for key, make in FIXTURES.items():
    frame, extra = make()
    report(key, frame, **extra)
frame = _frame(n=400)
q = (float(frame.Y.min()) - 1, float(frame.Y.max()) + 1)
report("cross-fitted TMLE", frame, estimator=_estimator(cross_fit=True, n_folds=3, q_bounds=q))
for cross_fit in (False, True):
    folds = {"cross_fit": True, "n_folds": 3, "q_bounds": q} if cross_fit else {"cross_fit": False}
    report(f"CTMLE strategy='derivative' cross_fit={cross_fit}", frame,
           estimator=CTMLE(**LEARNERS, simultaneous=False, random_state=1, strategy="derivative", **folds))
report("CTMLE strategy='oat'", frame,
       estimator=CTMLE(**LEARNERS, cross_fit=False, simultaneous=False, random_state=1, strategy="oat"))
report("CTMLE strategy='greedy'", frame,
       estimator=CTMLE(**LEARNERS, cross_fit=False, simultaneous=False, random_state=1))
companion = _frame(n=90, seed=9)
report("DR-TMLE with an evaluation companion (90 rows), walked at 90 rows", frame, rows=90,
       estimator=DRTMLE(**LEARNERS, reduced_outcome_learner=LinearRegression(),
                        reduced_mechanism_residual_learner=LinearRegression(), cross_fit=False,
                        simultaneous=False, random_state=1, evaluation=companion))
