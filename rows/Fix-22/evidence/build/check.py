"""Run from either checkout with its own import path."""

import hashlib
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import cleverly
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.estimator import _SequentialEstimator

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print(Path.cwd().name, "import verified")
warnings.simplefilter("ignore")
original = _SequentialEstimator._frequency_replicate
for case in ("plain", "cluster", "weight", "two-phase", "ten", "large"):
    n = {"ten": 10, "large": 40}.get(case, 8)
    i = np.tile(np.arange(n), 30)
    frame = pd.DataFrame(
        {
            "W": i // 4,
            "A": i // 2 % 2,
            "Y": i % 2,
            "group": np.arange(i.size) // 5,
            "wt": 1 + i // 4,
            "sampled": i % 2,
        }
    )
    roles = {
        "cluster": {"id": "group"},
        "weight": {"weights": "wt", "mechanism_law": "target"},
        "two-phase": {"phase_two": "sampled"},
    }.get(case, {})
    slow = None
    for fast in (False, True):
        seen = []

        def capture(self, *args, fast=fast, seen=seen, **kwargs):
            rep = original(self, *args, **kwargs) if fast else None
            seen.append(rep is not None)
            return rep

        try:
            with patch.object(_SequentialEstimator, "_frequency_replicate", capture):
                fit = LTMLE(
                    {"never": 0, "always": 1},
                    reference="never",
                    n_folds=1,
                    n_bootstrap=5,
                    outcome_learner=GLM(),
                    pseudo_learner=GLM(),
                    random_state=7,
                ).fit(
                    frame,
                    outcome="Y",
                    treatment=["A"],
                    baseline=["W"],
                    treatment_probabilities=np.full((len(i), 1), 0.5),
                    **roles,
                )
            b = fit.bootstrap
            arr = np.array([a[k] for a in (b.draws, b.std_errors) for k in sorted(a)])
            print(
                case, fast, seen, b.n_failed, arr.shape, hashlib.sha256(arr.tobytes()).hexdigest()
            )
            assert b.n_failed == 0 and np.isfinite(arr).all()
            if fast:
                assert slow is not None
                print("max gap", np.max(np.abs(arr - slow)))
                np.testing.assert_allclose(arr, slow, atol=1e-10, rtol=0)
            else:
                slow = arr
        except (TypeError, ValueError) as exc:
            print(case, fast, type(exc).__name__, str(exc)[:200])
