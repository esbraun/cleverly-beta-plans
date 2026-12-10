"""X167 p03: refusal rows of scope-and-refusals.md "The Deep LTMLE joint learner" not pinned by
tests/unit/test_joint_seam.py or test_torch_joint_learner.py, plus the no-torch path.

Each case must raise the documented type and reason before any network trains.
"""
from __future__ import annotations

import subprocess
import sys
import textwrap

import numpy as np

from _common import REGIMENS, SMALL, fit_kwargs, simulate  # noqa: F401

import cleverly.longitudinal.joint as joint_module
from cleverly.exceptions import CapabilityError
from cleverly.interventions import Incremental, Stochastic
from cleverly.learners.torch import TDTransformer
from cleverly.longitudinal import LTMLE, DynamicRegimen, Separable
from cleverly.longitudinal.data import Repeated


def _never(*a, **k):
    raise AssertionError("network trained on a refused fit")


joint_module.fit_networks = _never
frame = simulate(300, n_nodes=3, seed=2)
kw = fit_kwargs(3)


def case(name, build, fit_frame=None, fit_kw=None, expect="api_redirection"):
    try:
        build().fit(frame if fit_frame is None else fit_frame, **(kw if fit_kw is None else fit_kw))
    except CapabilityError as err:
        reason = getattr(getattr(err, "refusal", None), "reason", None)
        code = getattr(reason, "value", reason)
        ok = expect in str(code)
        print(f"{'PASS' if ok else 'FAIL'} {name}: CapabilityError {code}: {str(err)[:110]!r}")
    except Exception as err:  # noqa: BLE001
        print(f"FAIL {name}: {type(err).__name__}: {str(err)[:160]!r}")
    else:
        print(f"FAIL {name}: no refusal")


net = lambda: TDTransformer(random_state=0, **SMALL)  # noqa: E731

case("hazard_pooling pooled", lambda: LTMLE(REGIMENS, n_folds=2, joint_learner=net(), hazard_pooling="pooled"))
q = lambda frame_: np.column_stack([np.full(len(frame_), 0.5), np.full(len(frame_), 0.5)])  # noqa: E731
case(
    "stochastic policy",
    lambda: LTMLE(
        {"mix": DynamicRegimen("mix", (Stochastic(q, "half", density_kind="known"), 1, 1)), "never": 0},
        n_folds=2,
        joint_learner=net(),
    ),
)
case(
    "incremental tilt",
    lambda: LTMLE({"tilt": DynamicRegimen("tilt", (Incremental(2.0), Incremental(2.0), Incremental(2.0))), "never": 0}, n_folds=2, joint_learner=net()),
)
rng = np.random.default_rng(5)
rep = frame[["W1", "W2", "W3"]].copy()
for t in (1, 2, 3):
    rep[f"L{t}"] = rng.normal(size=len(rep))
    rep[f"A{t}"] = (rng.uniform(size=len(rep)) < 0.5).astype(float)
    rep[f"Y{t}"] = (rng.uniform(size=len(rep)) < 0.3).astype(float)
rkw = dict(fit_kwargs(3, censor=False), outcome=Repeated(["Y1", "Y2", "Y3"]))
case("repeated outcome", lambda: LTMLE(REGIMENS, n_folds=2, joint_learner=net()), fit_frame=rep, fit_kw=rkw)
cr = frame.copy()
for t in (1, 2, 3):
    cr[f"D{t}"] = np.where(cr[f"Y{t}"].notna(), 0.0, np.nan)
ckw = dict(kw, outcome={"event": ["Y1", "Y2", "Y3"], "death": ["D1", "D2", "D3"]})
case(
    "Separable",
    lambda: LTMLE(
        {"sep": Separable(arms={"event": 1, "death": 0}, first="event"), "never": 0},
        n_folds=2,
        joint_learner=net(),
        survival_model="hazard",
        targeting="one_step",
    ),
    fit_frame=cr,
    fit_kw=ckw,
)
const = frame.copy()
const["A1"] = np.where(const["A1"].notna(), 1.0, np.nan)
try:
    LTMLE(REGIMENS, n_folds=2, joint_learner=net()).fit(const, **kw)
    print("INFO constant-treatment node: fit ran (network monkeypatched away, so reaching fit_networks would assert)")
except AssertionError:
    print("INFO constant-treatment node: accepted, reached fit_networks")
except Exception as err:  # noqa: BLE001
    print(f"INFO constant-treatment node: {type(err).__name__}: {str(err)[:200]!r}")

code = textwrap.dedent(
    """
    import importlib.abc, sys
    class Block(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name == 'torch' or name.startswith('torch.'):
                raise ModuleNotFoundError("No module named 'torch'", name='torch')
            return None
    sys.meta_path.insert(0, Block())
    sys.path.insert(0, '.')
    from tests.unit._joint_seam_support import REGIMENS, fit_kwargs, simulate
    from cleverly.learners.torch import TDTransformer
    from cleverly.longitudinal import LTMLE
    learner = TDTransformer()
    print('construct ok')
    try:
        LTMLE(REGIMENS, n_folds=2, joint_learner=learner).fit(simulate(200), **fit_kwargs(3))
    except ImportError as err:
        print('ImportError', 'cleverly[torch]' in str(err), str(err)[:160])
    except Exception as err:
        print('OTHER', type(err).__name__, str(err)[:200])
    else:
        print('NO ERROR')
    """
)
out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
print("no-torch:", out.stdout.strip().replace("\n", " | "), out.stderr.strip()[-300:])
