"""Run from the library root with src and the root on PYTHONPATH."""

import ast
import inspect
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
from traceback import extract_tb
from unittest.mock import patch

import pandas as pd
import pytest
from numpydoc.validate import validate

import cleverly
from cleverly.validation import interval_check as ic
from tests.unit import test_estimator_contract as contract
from tests.unit import test_interval_check as interval
from tests.unit import test_refusal_codes as codes

root = Path("src/cleverly")
assert Path(cleverly.__file__).resolve() == (root / "__init__.py").resolve()


def rejected(test, *args):
    try:
        test(*args)
    except AssertionError as error:
        frame = extract_tb(error.__traceback__)[-1]
        print(test.__name__, frame.lineno, frame.line, str(error)[:90])
        return
    raise AssertionError(f"{test.__name__} passed unexpectedly")


def docstrings():
    checks = {"GL06", "GL07", "PR01", "PR02", "PR04", "PR10", "RT01"}
    for name in (
        "cleverly.study.CausalResult.check_interval",
        "cleverly._interval.IntervalCheckMixin.check_interval",
        "cleverly.validation.interval_check.check_interval",
    ):
        errors = [pair for pair in validate(name)["errors"] if pair[0] in checks]
        assert not errors, (name, errors)
        print(name, "passed")


def audit():
    counts = Counter()
    check = codes.TestEveryImplementationGapNamesAnItem().test_every_literal_gap_names_a_roadmap_id
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_bytes())
        check([(path.as_posix(), tree)])
        aliases = {"Refusal"}
        for node in ast.walk(tree):
            if isinstance(node, ast.alias) and node.name == "Refusal" and node.asname:
                aliases.add(node.asname)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if getattr(node.func, "id", getattr(node.func, "attr", "")) not in aliases:
                continue
            counts[len(node.args)] += 1
            assert len(node.args) <= 3 and not any(isinstance(a, ast.Starred) for a in node.args)
            if len(node.args) == 3:
                print(path.as_posix(), node.lineno, ast.unparse(node.args[2])[:90])
    print("Refusal calls by positional count", sorted(counts.items()))

    path = root / "validation/interval_check.py"
    source = path.read_text(encoding="utf-8")
    old = source.replace('roadmap="X82"', '"X82"')
    tree = ast.parse(old)
    rejected(check, [(path.as_posix(), tree)])
    gap = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_gap")
    scope = vars(ic).copy()
    exec(compile(ast.Module([gap], []), path.as_posix(), "exec"), scope)
    previous = scope["_gap"]
    current = ic._gap("Unsupported.")
    assert previous("Unsupported.") == current
    error = ic.CapabilityError.from_refusal(current)
    assert asdict(error.refusal)["roadmap"] == "X82"
    assert "X82 in docs/roadmap.md tracks this." in str(error)
    print(str(error))
    with patch.object(ic, "_gap", previous), pytest.MonkeyPatch.context() as mp:
        interval.test_refusals(mp)
    with (
        patch.object(ic, "_gap", lambda s: replace(previous(s), roadmap=None)),
        pytest.MonkeyPatch.context() as mp,
    ):
        rejected(interval.test_refusals, mp)


def backend():
    with patch.dict(contract.BACKEND_ROUTES):
        del contract.BACKEND_ROUTES["IntervalCheck"]
        rejected(contract.test_every_frame_emitting_class_declares_how_it_finds_the_backend)
    source = inspect.getsource(ic.IntervalCheck).replace("    backend: str | None", "")
    scope = vars(ic).copy()
    exec("from __future__ import annotations\n" + source, scope)
    with patch.object(ic, "IntervalCheck", scope["IntervalCheck"]):
        rejected(contract.test_the_field_route_really_carries_a_backend_field, "IntervalCheck")

    original = ic.IntervalCheck.to_frame

    def pandas_only(self):
        frame = original(replace(self, backend="pandas"))
        assert isinstance(frame, pd.DataFrame)
        return frame

    with patch.object(ic.IntervalCheck, "to_frame", pandas_only):
        rejected(interval.test_frame_keeps_the_backend_of_the_fit)


if __name__ == "__main__":
    docstrings()
    audit()
    backend()
    print("All controls behaved as expected.")
