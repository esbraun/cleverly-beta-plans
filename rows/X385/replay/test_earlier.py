"""Rule 8: a draw whose interval an older check hides with the rule on and off."""

import gzip
import io
import json
import sqlite3
from importlib import import_module
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

import bands
import extend
import inject
import replay
import streams
import worker
from test_withheld import CELL, SLUG, estimate, guard

OLD = "separated_score_plugin"


def old(value=0.5, status=OLD, name="m", variance=0.02):
    e = estimate(status, value)
    object.__setattr__(e, "name", name)
    object.__setattr__(e, "variance", variance)
    guard(e)


def draw(on=old, off=old, flag=False, slug=SLUG, family=CELL[0], seeds=(7, 7)):
    db = sqlite3.connect(":memory:")
    db.execute("create table draws(id text primary key,data text)")
    row = {"study": slug, "family": family, "cell": CELL[1], "stream": "study"}
    row.update({"state": "wait", "class": "B"})
    for side, act, seed in ((True, on, seeds[0]), (False, off, seeds[1])):

        def fit(key, x, act=act, side=side):
            if flag and side:
                inject.flags.append("level")
            act()
            return [{"estimate": 0.5}]

        loop = {
            "draw": lambda k, seed=seed: np.random.default_rng(seed),
            "fit_one": fit,
            "rows_at": None,
        }
        binding = [(350, True, 350, seeds[0], loop, [row])]
        with patch.object(streams, "binding", return_value=binding):
            worker.run(slug, 350, 351, side, db)
    return json.loads(db.execute("select data from draws").fetchone()[0])


@pytest.mark.parametrize("flag", [False, True])
def test_unaffected(flag):
    d = draw(flag=flag)
    assert d["pair"] and d["flag"] == flag and "stop" not in d
    assert d["on"]["earlier"] == d["off"]["earlier"]
    assert d["on"]["earlier"] == ["m", OLD, 0.5, np.sqrt(0.02)]
    assert d["on"]["rows"] == d["off"]["rows"] == []
    assert "withheld" not in d["on"] and "failure" not in d["on"]


@pytest.mark.parametrize(
    "case",
    [
        {"slug": "learned-rule-cvtmle"},
        {"family": bands.S.FAMILY},
        {"off": lambda: None},
        {"off": lambda: old(0.6)},
        {"off": lambda: old(name="other")},
        {"off": lambda: old(status="constant_node_plugin")},
        {"off": lambda: guard(estimate(OLD), message="something else")},
        pytest.param(
            {"off": lambda: old(status="out_of_range_plugin")}, id="older-reason"
        ),
        pytest.param({"off": lambda: old(variance=0.03)}, id="standard-error"),
        {"seeds": (7, 8)},
        {"on": lambda: old(status="influence_curve")},
        {"on": lambda: old(value=float("nan"))},
        # The rule hid the interval, and the older check only shows up without it.
        {"on": lambda: old(status="constant_node_plugin"), "flag": True},
        {"on": lambda: old(status="constant_node_plugin")},
    ],
)
def test_stops(case):
    with pytest.raises(RuntimeError):
        draw(**case)


def test_extension_no_hit():
    loop = {"draw": None, "fit_one": lambda key, x: old()}
    got = extend.fit(SLUG, 350, loop)
    assert got["flag"] is False and got["hits"] == []
    assert got["earlier"] == ["m", OLD, 0.5, np.sqrt(0.02)]
    with pytest.raises(RuntimeError):
        extend.fit("learned-rule-cvtmle", 350, loop)


def extension_hit(name, *, level=None, stratum=False):
    tm = import_module("cleverly.estimators.tmle")

    def arms(*, outcome, hits):
        if outcome is not None:
            hits[0] = [(1.0, 0.0)]
            inject.flags.append("level")

    def build(self, data, **kw):
        hits = {}
        extend.probe_codes(arms, outcome=[0], hits=hits)
        assert not hits
        tm.READS_SINK.get().update(m={0}, other={1})
        return {"m": None, "other": None}

    def measured(key, x, z=0):
        data = SimpleNamespace(strata=[1], stratum_label=lambda i: "W2=1")
        tm.TMLE._estimates_for(
            None, data, intermediate_value=level, index=[0] if stratum else None
        )
        old(name=name)

    with patch.object(tm.TMLE, "_estimates_for", build):
        return extend.fit(
            SLUG, ("exceptional", 350), {"draw": None, "fit_one": measured}
        )


def test_extension_collision():
    with pytest.raises(RuntimeError, match="350.*X385.*m"):
        extension_hit("m")


def test_extension_other_hit():
    got = extension_hit("other")
    assert got["flag"] and got["earlier"][0] == "other"


def test_extension_level_and_stratum():
    assert extension_hit("m", level=1)["flag"]
    assert extension_hit("m", stratum=True)["flag"]
    with pytest.raises(RuntimeError, match="350"):
        extension_hit("m", level=0)
    with pytest.raises(RuntimeError, match="350"):
        extension_hit("m[W2=1]", stratum=True)


def verify(d):
    row = {"family": CELL[0], "cell": CELL[1]}
    binding = [(350, True, 350, 7, None, [row])]
    data = io.BytesIO(gzip.compress(json.dumps(dict(d, cells=[CELL])).encode()))
    with patch.object(streams, "binding", return_value=binding):
        replay.verify_keys(
            {"study": SLUG, "start": 350, "end": 351}, data, {"keys": 1, "pairs": 1}
        )


@pytest.mark.parametrize("flag", [False, True])
def test_verify_valid(flag):
    verify(draw(flag=flag))


@pytest.mark.parametrize(
    "field,value",
    [
        pytest.param("earlier", ["m", OLD, 0.5], id="short"),
        pytest.param("earlier", ["m", OLD, 0.5, 0.1, 0], id="long"),
        pytest.param("earlier", ["m", "influence_curve", 0.5, 0.1], id="shown"),
        ("earlier", ["m", "unmeasured_estimand_plugin", 0.5, 0.1]),
        ("earlier", ["m", "constant_arm_cell_plugin", 0.5, 0.1]),
        ("earlier", ["m", OLD, float("inf"), 0.1]),
        ("earlier", ["m", OLD, 0.5, float("-inf")]),
        ("earlier", ["m", OLD, True, 0.1]),
        ("sample_seeds", []),
        ("sample_seeds", [7.0]),
        ("sample_seeds", [9]),
    ],
)
def test_verify_invalid(field, value):
    d = draw()
    for side in ("on", "off"):
        d[side][field] = value
    with pytest.raises(AssertionError):
        verify(d)


@pytest.mark.parametrize("side", ["on", "off"])
@pytest.mark.parametrize(
    "field,value", [("failure", ""), ("bands", [{"cell": "b"}]), ("band", {})]
)
def test_verify_conflict(side, field, value):
    d = draw()
    d[side][field] = value
    with pytest.raises(AssertionError):
        verify(d)
