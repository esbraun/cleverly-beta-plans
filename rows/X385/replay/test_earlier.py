"""Rule 8: a draw whose interval an older check hides with the rule on and off."""

import json
import sqlite3
from unittest.mock import patch

import numpy as np
import pytest
from test_withheld import CELL, SLUG, estimate, guard

import bands
import extend
import inject
import streams
import worker

OLD = "separated_score_plugin"


def old(value=0.5, status=OLD, name="m"):
    e = estimate(status, value)
    object.__setattr__(e, "name", name)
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
        binding = [(350, True, 350, 350, loop, [row])]
        with patch.object(streams, "binding", return_value=binding):
            worker.run(slug, 350, 351, side, db)
    return json.loads(db.execute("select data from draws").fetchone()[0])


@pytest.mark.parametrize("flag", [False, True])
def test_unaffected(flag):
    d = draw(flag=flag)
    assert d["pair"] and d["flag"] == flag and "stop" not in d
    assert d["on"]["earlier"] == d["off"]["earlier"]
    assert d["on"]["earlier"][:3] == ["m", OLD, 0.5]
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


@pytest.mark.parametrize("flag", [False, True])
def test_extension(flag):
    def fit(key, x):
        if flag:
            inject.flags.append("level")
        old()

    loop = {"draw": None, "fit_one": fit}
    got = extend.fit(SLUG, 1, loop)
    assert got["flag"] == flag and got["earlier"][1] == OLD
    with pytest.raises(RuntimeError):
        extend.fit("learned-rule-cvtmle", 1, loop)
