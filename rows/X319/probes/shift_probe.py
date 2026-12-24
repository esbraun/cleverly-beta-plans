"""Refit the leading replicates of a study's cells and keep the rows, for a base-to-head pair.

Run it from a checkout of cleverly-tmle, once at the base and once at the head::

    PYTHONPATH=src:. python shift_probe.py <module> <properties|primary> <R> <out> \
        [--budget SECONDS] [--only KEYS.json]

It takes the study's own keys, draws and fits through
``tests.studies.evidence.replication.fit_replicates``, keeps keys with replicate < R, and never
reads a summary or a verdict.  At the head it records, for each key, whether the leverage
correction ran, the smallest degrees of freedom of any combination read, the largest share its
data cannot show and whether a count was under the label floor.  A cell none of whose first two
keys runs the correction is skipped after them: its fits do not read the changed code.
``--budget`` stops a cell once its fits took that long, and the pair then has fewer replicates.
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import pickle
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("module")
parser.add_argument("phase", choices=("properties", "primary"))
parser.add_argument("replicates", type=int)
parser.add_argument("out", type=Path)
parser.add_argument("--budget", type=float, default=math.inf)
parser.add_argument("--only", type=Path)
arguments = parser.parse_args()

from tests.studies.evidence import replication  # noqa: E402

state: dict[str, Any] = {}


def _reset() -> None:
    state.update(corrected=0, df=math.inf, share=0.0, sparse=False)


try:
    from cleverly.inference import _projection_leverage as leverage
except ImportError:
    leverage = None  # the base

if leverage is not None:
    from cleverly import effect_curves, msm
    from cleverly.longitudinal import blip
    from cleverly.longitudinal import msm as longitudinal_msm

    shipped = leverage.correct

    def _correct(*args: Any, **kw: Any) -> Any:
        state["corrected"] += 1
        return shipped(*args, **kw)

    leverage.correct = _correct
    for owner in (effect_curves, msm, blip, longitudinal_msm):
        if getattr(owner, "correct", None) is shipped:
            owner.correct = _correct
    design = leverage.DecidingDesign
    for name, reduce in (("deciding_dfs", min), ("unestimable_shares", max), ("sparse", max)):
        original = getattr(design, name)

        def logged(self: Any, a: Any, _o: Any = original, _n: str = name, _r: Any = reduce) -> Any:
            value = _o(self, a)
            slot = {"deciding_dfs": "df", "unestimable_shares": "share", "sparse": "sparse"}[_n]
            if len(value):
                state[slot] = _r(state[slot], _r(value.tolist()))
            return value

        setattr(design, name, logged)


def _records(value: Any) -> list[dict[str, Any]]:
    if isinstance(value, dict):
        return [value] if any(k in value for k in ("estimate", "std_error", "p_value")) else [
            row for item in value.values() for row in _records(item)
        ]
    if isinstance(value, pd.DataFrame):
        return value.to_dict("records") if len(value) < 5_000 and "estimate" in value else []
    if isinstance(value, (list, tuple)):
        return [row for item in value for row in _records(item)]
    return []


def _plain(name: str) -> str:
    """A key without the address of a function in it, which differs between two processes."""
    return re.sub(r" at 0x[0-9a-f]+", "", name)


kept: list[dict[str, Any]] = []
log: list[dict[str, Any]] = []
only = None if arguments.only is None else set(map(_plain, json.loads(arguments.only.read_text())))


def _probe(keys: Any, fit_one: Any, *, label: str, cell_of: Any, replicate_of: Any,
           draw: Any = None, **_: Any) -> Any:
    spent: dict[str, float] = defaultdict(float)
    seen: dict[str, list[bool]] = defaultdict(list)
    values, done = [], []
    chosen = sorted((k for k in keys if replicate_of(k) < arguments.replicates), key=replicate_of)
    for key in chosen:
        name = _plain(f"{label}|{key!r}")
        cell = str(cell_of(key))
        if only is not None and name not in only:
            continue
        if only is None and (
            spent[cell] > arguments.budget or (len(seen[cell]) >= 2 and not any(seen[cell]))
        ):
            continue
        drawn = None if draw is None else draw(key)
        _reset()
        start, error = time.process_time(), ""
        try:
            value = fit_one(key, drawn)
        except Exception as caught:  # recorded, and compared between the sides
            value, error = None, f"{type(caught).__name__}: {caught}"[:300]
        took = time.process_time() - start
        spent[cell] += took
        seen[cell].append(math.isfinite(state["df"]) or state["corrected"] > 0 or bool(error))
        log.append({"key": name, "group": cell, "seconds": took, "error": error, **state})
        rows = [] if error else _records(value)
        kept.extend({"key": name, "position": i, **row} for i, row in enumerate(rows))
        if not error:
            values.append(value)
            done.append(key)
    dump()
    raise SystemExit(0) if arguments.phase == "primary" else _Next(values, done)


class _Next(Exception):
    """One loop is finished; the module's own post-processing is not wanted."""


def dump() -> None:
    arguments.out.parent.mkdir(parents=True, exist_ok=True)
    with arguments.out.open("wb") as handle:
        pickle.dump({"rows": pd.DataFrame(kept), "log": pd.DataFrame(log)}, handle)


def _loop(keys: Any, fit_one: Any, **kw: Any) -> Any:
    try:
        return _probe(keys, fit_one, **kw)
    except _Next as finished:
        values, done = finished.args
        return replication.Outcomes(keys=done, fitted=values)


replication.fit_replicates = _loop
module = importlib.import_module(arguments.module)
_reset()
try:
    if arguments.phase == "primary":
        module.draw_and_fit(replicates=arguments.replicates, n=module.PRIMARY_N, n_jobs=1)
    else:
        module.generate_property_rows(n_jobs=1)
except SystemExit:
    pass
except Exception as caught:  # the summary of a truncated run; the rows are kept already
    print(f"after the loops: {type(caught).__name__}: {str(caught)[:200]}")
dump()
frame = pd.DataFrame(log)
if len(frame):
    table = frame.groupby("group").agg(
        fits=("key", "size"), corrected=("corrected", "max"), df=("df", "min"),
        share=("share", "max"), sparse=("sparse", "mean"), seconds=("seconds", "mean"),
        errors=("error", lambda e: (e != "").sum()),
    )
    print(table.to_string())
