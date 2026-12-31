"""Run from a library worktree. Each edit is confined to one context."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from textwrap import dedent
import warnings, inspect, traceback
import pytest, cleverly
from cleverly.inference import influence as inf, results, multiplier
from tests.unit import test_constant_level as tests
from tests.studies import correlated_contrast_interval as c

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.filterwarnings("ignore")
P = inf.ParameterEstimate


def run(key):
    fn = getattr(tests, "test_level_pair_" + key)
    if key == "reach":
        for k in (2, 3):
            fn(k)
    elif key == "saved":
        with TemporaryDirectory() as d:
            fn(Path(d))
    elif key == "folds":
        for a, b in [(False, False), (False, True), (True, False)]:
            with pytest.MonkeyPatch.context() as mp:
                fn(mp, a, b)
    else:
        fn()


def trial(label, key, owner, name, old, new):
    original = getattr(owner, name)
    src = dedent(inspect.getsource(original))
    assert old in src, old
    scope = {}
    exec(
        "from __future__ import annotations\n" + src.replace(old, new, 1),
        original.__globals__,
        scope,
    )
    with patch.object(owner, name, scope[name]):
        try:
            run(key)
        except Exception as exc:
            where = [
                x for x in traceback.extract_tb(exc.__traceback__) if x.name.startswith("test_")
            ][-1]
            print(label, where.name, where.lineno, type(exc).__name__, flush=True)
        else:
            raise AssertionError("survived " + label)
    assert getattr(owner, name) is original
    run(key)
    print("restored pass", flush=True)


trial("C1 drop H", "reach", P, "_assemble_difference", '"_added", self._hidden', '"_added", 0.')
trial("C1 require positive", "reach", P, "_resolve_level", "required is not None", "required")
trial(
    "C1 twice",
    "reach",
    P,
    "_assemble_difference",
    '"_added", self._hidden',
    '"_added", 2*self._hidden',
)
trial(
    "C2 left record only",
    "records",
    P,
    "_resolve_level",
    "tuple(p._record for p in self.components) == self._level_records",
    "self.components[0]._record is self._level_records[0]",
)
trial(
    "C2 empty group",
    "records",
    P,
    "_assemble_difference",
    "require_group=True",
    "require_group=False",
)
trial(
    "C3 unpaid",
    "limit",
    P,
    "_resolve_level",
    "self._hidden == self._added == required",
    "self._hidden == required",
)
trial(
    "C4 remove ratio veto",
    "veto",
    results,
    "_status_before_deciding",
    "status = inference_status(estimates, chosen)",
    "status='influence_curve'",
)
trial("C5 publish fold", "folds", P, "_resolve_level", "and not self._fold_diagnostic", "and True")
trial(
    "C6 lose status on load",
    "saved",
    P,
    "__getstate__",
    "return state",
    "state.pop('_level_loss',None); return state",
)
trial(
    "C6 derive again", "saved", results, "inference_status", "estimates[name]._level_loss or ", ""
)
trial(
    "C7 include in band",
    "family",
    multiplier,
    "band_member",
    'not getattr(estimate, "_restored", False)',
    "True",
)
trial("C7 bootstrap", "family", inf, "bootstrap_is_diagnostic", "estimate._restored", "False")
trial("C8 public MOVER", "reader", c, "measure", "e._private_arms()", "e.components")
trial("C8 erase miss", "reader", c, "measure", "int(low <= truth <= high)", "1")
trial(
    "C8 cutoff",
    "reader",
    P,
    "_resolve_level",
    "self._hidden == self._added == required",
    "self._hidden == required",
)
from tests.studies.evidence import simultaneous

trial(
    "C8 whole family",
    "whole_family",
    simultaneous,
    "joint_coverage_rows",
    'or getattr(value, "_restored", False)',
    "or False",
)
