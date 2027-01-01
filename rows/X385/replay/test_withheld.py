"""Exercise real refusal tracebacks through the worker and both reductions."""

import gzip
import json
import sqlite3
import sys
from types import FunctionType, SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from cleverly.inference.influence import ParameterEstimate
from tests.studies import canonical_incremental_interventions as inc
from tests.studies import working_model_few_events as events

import bands
import extend
import holds
import inject
import other_readers as other
import reduce_gates
import replay
import sampled
import streams
import worker

STATUS = "constant_node_plugin"
SLUG = "learned-rule-fold-covariance"
CELL = ("exceptional", "ey_learned_rule[learned rule]")


def estimate(status=STATUS, value=0.5):
    e = ParameterEstimate(
        name="m",
        psi=value,
        influence_curve=np.linspace(-1, 1, 50),
        variance=0.02,
        n=50,
        n_clusters=50,
    )
    object.__setattr__(e, "inference", status)
    return e


def guard(
    e,
    module="tests.studies._fake",
    message="a non-finite estimate or standard error (rule L4)",
):
    def read(estimate, reason):
        raise RuntimeError(reason)

    FunctionType(read.__code__, {"__name__": module})(e, message)


def draw(klass="B", family=CELL[0], fail=None, flag=True, off=None, seed=23):
    db = sqlite3.connect(":memory:")
    db.execute("create table draws(id text primary key,data text)")
    r = {
        "study": SLUG,
        "family": family,
        "cell": CELL[1],
        "stream": "study",
        "state": "wait",
        "gate": "performance",
        "before": "True",
        "draws": "2000",
        "role": "",
    }
    r["class"] = klass
    calls = []

    def fit(key, x):
        calls.append(on)
        if on:
            if flag:
                inject.flags.append("level")
            if fail:
                fail()
            guard(estimate())
        if off:
            off()
        return [{"estimate": 0.5}]

    for on in (True, False):
        loop = {
            "draw": lambda k, on=on: np.random.default_rng(23 if on else seed),
            "fit_one": fit,
            "rows_at": None,
        }
        binding = [(23, True, 23, 23, loop, [r])]
        with patch.object(streams, "binding", return_value=binding):
            for _ in range(2):
                try:
                    worker.run(SLUG, 23, 24, on, db)
                except RuntimeError:
                    saved = json.loads(
                        db.execute("select data from draws").fetchone()[0]
                    )
                    assert saved.get("stop") and "failure" not in saved.get("off", {})
                    raise
    assert calls == [True, False]
    d = json.loads(db.execute("select data from draws").fetchone()[0])
    db.close()
    assert d["flag"] and d["pair"] and "changed" not in d
    assert d["on"]["rows"] == [] and "failure" not in d["on"]
    assert d["on"]["withheld"] == {"name": "m", "status": STATUS}
    assert d["off"]["rows"] and d["off"]["sample_seeds"] == [23]
    return r, dict(d, cells=[list(CELL)])


@pytest.mark.parametrize("field", ["std_error", "ci", "pvalue"])
def test_library(field):
    draw(fail=lambda: getattr(estimate(), field))


@pytest.mark.parametrize(
    "fail",
    [
        lambda: guard(estimate("influence_curve")),
        lambda: guard(estimate(value=float("nan"))),
        lambda: estimate("estimated_mechanism_plugin").std_error,
        lambda: guard(estimate(), message="something else"),
        lambda: guard(estimate(), module="cleverly.fake"),
    ],
)
def test_controls(fail):
    with pytest.raises(RuntimeError):
        draw(fail=fail)


def test_band():
    with pytest.raises(RuntimeError, match="non-finite"):
        draw(family=bands.S.FAMILY)


def test_no_flag():
    with pytest.raises(RuntimeError, match="non-finite"):
        draw(flag=False)


def test_off_error():
    def fail():
        raise FloatingPointError("bad fit")

    with pytest.raises(RuntimeError, match="bad fit"):
        draw(off=fail)


def test_sample_seed():
    with pytest.raises(RuntimeError, match="random streams changed"):
        draw(seed=24)


def test_resume():
    draw("A")


@pytest.mark.parametrize("klass,known", [("A", False), ("B", False), ("A", True)])
def test_readings(tmp_path, klass, known):
    row, held = draw(klass)
    jobs = [{"study": SLUG, "start": "0"}]
    with gzip.open(tmp_path / (SLUG + "-0.jsonl.gz"), "wt") as f:
        for i in range(400):
            d = dict(held, index=i, known=known)
            if i != 23:
                d.update(flag=False, on={"cpu": 1})
            f.write(json.dumps(d) + "\n")
    seen = []

    def read(study, r, loss, exact=False):
        study.details = {}
        seen.append((loss[CELL], exact))
        if not exact:
            return True, False, True
        x = pd.DataFrame({"replicate": range(400), "covered": 1})

        def check_cell(args):
            frame = args[1]
            if len(frame) == 400:
                assert frame.loc[frame.covered == 0, "replicate"].tolist() == [23]
            else:
                assert len(frame) == 399 and 23 not in frame.replicate.values
            return {"passed": True}

        with patch.object(sampled.performance, "_cell", check_cell):
            readings = sampled.primary(
                study.record, x, (study.record.implementation, *CELL), loss[CELL], True
            )
        return True, *readings

    def keys(slug, lookup):
        yield lookup[True, *CELL], 400, 400, 123, None

    with (
        patch.object(streams, "gates", lambda **kw: [row]),
        patch.object(sampled.Study, "read", read),
        patch.object(extend, "registered", keys),
    ):
        reduce_gates.reduce(jobs, tmp_path)
        items = extend.load_items(tmp_path)
        assert len(items) == 1 and items[0]["withheld"]
        if known:
            assert not holds.stopped(tmp_path)
            assert seen == [({23}, True)] and items[0]["state"] == "closed"
            return
        assert seen == [(int(np.ceil(reduce_gates.upper(1, 400) * 2000)), False)]
        tasks = extend.plan(items, jobs, tmp_path)
        db = sqlite3.connect(":memory:")
        extend.checkpoint(db, {})
        with (
            patch.object(extend, "fit", return_value={"flag": False}) as fit,
            patch.object(extend, "available", return_value=1000),
        ):
            extend.finish(
                db, items, tasks, tmp_path, SimpleNamespace(tick=lambda: None)
            )
            extend.finish(
                db, extend.load_items(tmp_path), tasks, tmp_path, None, final=True
            )
            assert fit.call_count == 1
        assert not holds.stopped(tmp_path)
        assert seen[1:] == [({23}, True), ({23}, True)]


def test_pair():
    _, d = draw()
    record = inc.STUDY
    scenario, estimand = next(iter(record.paired_cells()))
    frame = pd.DataFrame(
        {
            "implementation": np.repeat([record.implementation, record.reference], 30),
            "replicate": np.tile(np.arange(30), 2),
            "scenario": scenario,
            "estimand": estimand,
            "covered": 1,
        }
    )
    study = SimpleNamespace(record=record, primary_rows=frame)
    r = {"family": scenario, "cell": estimand, "before": "True"}
    with patch.object(
        other, "pair_read", return_value=SimpleNamespace(passed=True)
    ) as reader:
        other.paired(study, r, {d["index"]}, True)
    miss, kept = [c.args[1] for c in reader.call_args_list]
    assert miss.loc[miss.covered == 0, "implementation"].tolist() == [
        record.implementation
    ]
    assert len(kept) == 58 and 23 not in kept.replicate.values


def test_private():
    from tests.studies import learned_regimen_fold_covariance as m

    _, d = draw()
    n = 200
    rows = pd.DataFrame(
        {
            "estimate": np.sin(np.arange(n)),
            "truth": 0.0,
            "se": 0.7,
            "shown": True,
            "status": "ok",
            "corrected": True,
            "fallback": False,
            "covered": 1,
            "plugin": 1,
            "cause": "",
        }
    )
    rows.loc[0, "shown"] = False
    k = int(np.ceil(reduce_gates.upper(int(d["flag"]), 400) * n))
    assert other.regimen(m, rows, "primary", "missing", k) == (True, False, True)


def test_window():
    _, d = draw()
    n = events.LOSS_SAMPLE
    band = (0.0, events.CELLS["loss_confounded"].loss_limit)

    def read(z, loss):
        return other.window(
            events, "loss", "x", z, np.arange(len(z)), n, band, loss, withhold=True
        )

    late = [0] * n + [1] * 50
    assert read(late, {d["index"]}) == (True, True, True)
    assert read(late[: n - 1], {23}) == (False, False, False)
    assert read([1] * 60 + late, {23}) == (False, False, False)
    assert read(late, 25) == (True, False, True)
    with patch.object(events, "_share_gate", wraps=events._share_gate) as reader:
        read(late, {23, n + 1})
        assert [
            (len(c.args[2]), c.args[3], sum(c.args[2])) for c in reader.call_args_list
        ] == [(n, n, 0), (n, n, 1), (n - 1, n - 1, 0)]


def test_decisions():
    from itertools import combinations

    z = np.array([1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
    owners = np.array([1, 1, 1, 1, 2, 2, 3, 4, 5, 5, 5])
    for band in ((0.05, 1.0), (0.0, 0.99), (0.10, 1.0), (0.0, 0.999)):

        def passes(cut, band=band):
            kept = z[:10][~np.isin(owners[:10], cut)]
            return events._share_gate("case", "x", kept, len(kept), band)[-1]

        assert other.window(events, "case", "x", z, owners, 10, band, {1, 5})[
            -1
        ] == passes([1, 5])
        assert other.window(events, "case", "x", z, owners, 10, band, 2)[-1] == all(
            passes(c) for c in combinations(range(1, 6), 2)
        )


def test_thin_window():
    import dataclasses

    cell = dataclasses.replace(events.THIN_CELLS["hazard_140"], kept=10)
    name = "hazard_140__one__corrected"
    rows = pd.DataFrame(
        {
            "replicate": np.tile(np.arange(11), 2),
            "property": events.THIN_FAMILY,
            "cell": [name] * 11 + [name.replace("corrected", "first_order")] * 11,
            "width": [0.5] * 10 + [100.0] + [1.0] * 11,
        }
    )
    with patch.object(events, "THIN_CELLS", {cell.name: cell}):
        assert other.thin(events, rows, name, 1, working=True) == (True, True, True)
        assert other.thin(
            events, rows.loc[rows.replicate < 9], name, 1, working=True
        ) == (False, False, False)


def test_stops(tmp_path):
    jobs = [
        {"study": s, "start": "0", "end": "1", "keys": "1"}
        for s in ("bad", "good", "other")
    ]
    calls = []

    def stage(cmd, check):
        action, slug, _start = cmd[-3:]
        calls.append((action, slug))
        if slug != "good":
            holds.record(tmp_path, slug, action, "broken")

    with (
        patch.object(replay, "OUT", tmp_path),
        patch.object(replay.subprocess, "run", stage),
    ):
        replay.run(jobs)
        replay.run(jobs)
    assert calls == [
        ("screen", "bad"),
        ("screen", "good"),
        ("pair", "good"),
        ("screen", "other"),
        ("screen", "good"),
        ("pair", "good"),
    ]
    assert set(holds.stopped(tmp_path)) == {"bad", "other"}
    with patch.object(reduce_gates, "study_rows", lambda slug, *_: [{"study": slug}]):
        reduce_gates.reduce(jobs, tmp_path)
    assert extend.load_items(tmp_path) == [{"study": "good"}]


def test_worker_stop(tmp_path):
    job = {"study": "broken", "start": "0", "end": "1", "keys": "1"}
    limits = SimpleNamespace(LOCK_EX=1, LOCK_NB=2, flock=lambda *_: None)
    with (
        patch.dict(sys.modules, fcntl=limits),
        patch.object(replay, "OUT", tmp_path),
        patch.object(replay, "stamp", return_value={}),
        patch.object(inject, "observe"),
        patch.object(worker, "run", side_effect=ValueError("broken fit")),
    ):
        replay.execute(job, False, SimpleNamespace(tick=lambda: None))
    assert "broken fit" in holds.stopped(tmp_path)["broken"]["error"]


def test_cap_all(tmp_path):
    (tmp_path / "STOP").touch()
    with patch.object(replay, "OUT", tmp_path), pytest.raises(holds.BudgetStop):
        replay.run([{"study": "other", "start": "0"}])


def test_reduce_stop(tmp_path):
    def read(slug, *_):
        yield {"study": slug}
        if slug == "bad":
            raise ValueError("split band")

    with patch.object(reduce_gates, "study_rows", read):
        reduce_gates.reduce([{"study": s} for s in ("bad", "good")], tmp_path)
    assert extend.load_items(tmp_path) == [{"study": "good"}]
    assert "split band" in holds.stopped(tmp_path)["bad"]["error"]


def test_extend_stop(tmp_path):
    db = sqlite3.connect(":memory:")
    extend.checkpoint(db, {})
    tasks = {
        s: {
            "study": s,
            "seconds": 1,
            "count": 1,
            "flags": [],
            "cells": [[True, "q", "x"]],
        }
        for s in ("bad", "good")
    }
    items = [{"row": {"study": s}, "state": "closed"} for s in tasks]

    def keys(slug, lookup):
        yield slug, 400, slug, 1, None

    calls = []

    def fit(slug, key, _):
        calls.append(key)
        if key == "bad":
            raise RuntimeError("probe")
        return {"flag": False}

    with (
        patch.object(extend, "registered", keys),
        patch.object(extend, "fit", fit),
        patch.object(extend, "available", return_value=200),
    ):
        for _ in range(2):
            extend.finish(
                db, items, tasks, tmp_path, SimpleNamespace(tick=lambda: None)
            )
        with pytest.raises(SystemExit, match="Stopped"):
            extend.finish(db, items, tasks, tmp_path, None, final=True)
    assert calls == ["bad", "good"]
    assert json.loads((tmp_path / "extended.jsonl").read_text()) == items[1]


def test_parity():
    record = inc.STUDY
    study = sampled.Study(inc, None)
    scenario, estimand = next(iter(record.paired_cells()))
    study.primary_rows = pd.DataFrame(
        {
            "implementation": np.repeat([record.implementation, record.reference], 3),
            "scenario": scenario,
            "estimand": estimand,
            "replicate": [0, 1, 2] * 2,
            "estimate": [1, 0, 0, 0, 0, 0],
            "std_error": 0.5,
        }
    )
    r = {
        "family": scenario,
        "cell": estimand,
        "gate": "parity",
        "role": "G1 estimate",
        "before": "False",
    }
    assert study.read(r, {(scenario, estimand): 1}) == (False, False, False)
    assert study.read(r, {(scenario, estimand): {0}}, True) == (False, False, True)


@pytest.mark.parametrize("stat", ["S7", "S9"])
def test_linked(stat):
    q = [("p", "a"), ("p", "b")]
    rows = pd.DataFrame(
        {
            "property": "p",
            "cell": np.repeat(["a", "b"], 4),
            "replicate": [0, 1, 2, 3] * 2,
            "covered": 1,
            "requested_replicates": 4,
            "failed_replicates": 0,
        }
    )
    ctx = sampled.pf.Context(inc.STUDY, rows, pd.DataFrame())
    row = pd.Series({"property": "p", "cell": "a"})
    seen = []

    def candidates(context, row):
        seen.append((len(context.rows), context.rows.covered.sum()))
        return [("read", SimpleNamespace(passed=True))]

    c = SimpleNamespace(
        statistic=stat,
        reads=lambda *_: q,
        read=lambda *_: SimpleNamespace(passed=True),
        applies=lambda *_: True,
        candidates=candidates,
    )
    with patch.object(
        sampled.pf, "rule_for", return_value=SimpleNamespace(clauses=[c])
    ):
        assert sampled.properties(ctx, None, row, dict.fromkeys(q, 1), False)[1] is None
        assert sampled.properties(ctx, None, row, {key: {1} for key in q}, True) == (
            True,
            True,
        )
    assert seen == ([(8, 6), (6, 6)] if stat == "S7" else [(6, 6)])


def test_shared(tmp_path):
    row, d = draw("A")
    alias = dict(row, cell="alias")
    d.update(known=True)
    with gzip.open(tmp_path / (SLUG + "-0.jsonl.gz"), "wt") as f:
        f.write(json.dumps(d) + "\n")
    with (
        patch.object(
            streams,
            "gates",
            lambda inventory=False: [row, alias] if inventory else [row],
        ),
        patch.object(sampled.Study, "read", return_value=(True, True, True)),
    ):
        reduce_gates.reduce([{"study": SLUG, "start": "0"}], tmp_path)
    assert [a["row"]["cell"] for a in extend.load_items(tmp_path)] == [CELL[1], "alias"]
