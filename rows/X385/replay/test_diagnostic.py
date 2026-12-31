"""A class A study that writes the diagnostic limits of a withheld interval."""

import json
import sqlite3
from unittest.mock import patch

import numpy as np
import pytest
from cleverly.inference.influence import ParameterEstimate

import bands
import inject
import replay
import streams
import worker

SLUG = "few-cluster-cross-fitted-ltmle"
NAME = "ey_regimen[treat then continue if l2 positive]"
OTHER = "ate_regimen[treat then continue if l2 positive vs never]"
HELD = "constant_node_plugin"
T18 = 2.10092204024096


@pytest.fixture(scope="module", autouse=True)
def reads():
    old = ParameterEstimate.__post_init__, ParameterEstimate.plugin_interval
    inject.observe(False)
    yield
    ParameterEstimate.__post_init__, ParameterEstimate.plugin_interval = old


def estimate(
    status="influence_curve", df=18, name=NAME, value=0.5, variance=0.01, alpha=0.05
):
    return ParameterEstimate(
        name=name,
        psi=value,
        influence_curve=np.linspace(-1, 1, 50),
        variance=variance,
        n=50,
        n_clusters=20,
        inference=status,
        reference_df=df,
        alpha=alpha,
    )


def row(e, truth=0.5, **change):
    low, high = e.plugin_interval
    out = {
        "estimand": e.name,
        "truth": truth,
        "estimate": e.psi,
        "std_error": e.plugin_std_error,
        "ci_lower": low,
        "ci_upper": high,
        "covered": int(low <= truth <= high),
    }
    return dict(out, **change)


def shown(**change):
    return row(estimate(), **change)


def withheld(**change):
    return row(estimate(HELD, None), **change)


def draw(
    on_rows,
    off_rows=lambda: [shown()],
    flag=True,
    band=False,
    family="equal",
    slug=SLUG,
):
    db = sqlite3.connect(":memory:")
    db.execute("create table draws(id text primary key,data text)")
    r = {"family": family, "cell": NAME, "stream": "s", "state": "wait", "class": "A"}

    def fit(key, x):
        if not on:
            return off_rows()
        if flag:
            inject.flags.append("level")
        if band:
            bands.observations.append({"cell": NAME, "covers": True})
        return on_rows()

    # An unflagged fit is paired only in the smoke run.
    for on in (True, False):
        loop = {"draw": np.random.default_rng, "fit_one": fit, "rows_at": None}
        binding = [(0, True, 0, 0, loop, [r])]
        with patch.object(streams, "binding", return_value=binding):
            worker.run(slug, 0, 1, on, db, smoke=not flag)
    return json.loads(db.execute("select data from draws").fetchone()[0])


@pytest.mark.parametrize("truth", [0.5, 0.298])
def test_limits(truth):
    d = draw(lambda: [withheld(truth=truth)], lambda: [shown(truth=truth)])
    assert d["on"]["withheld"] == {"name": NAME, "status": HELD}
    assert d["on"]["rows"] == [] and d["off"]["rows"] == [shown(truth=truth)]
    assert d["on"]["diagnostic_rows"] == [withheld(truth=truth)]
    assert d["flag"] and d["pair"] and "stop" not in d
    assert d["off"]["rows"][0]["covered"] == 1
    assert d["on"]["diagnostic_rows"][0]["covered"] == int(truth == 0.5)


def test_equal_rows():
    assert "withheld" not in draw(lambda: [shown()])["on"]


def test_other_rows_stay():
    other = estimate(name="other")
    d = draw(lambda: [row(other), withheld()], lambda: [row(other), shown()])
    assert d["on"]["moved"] == {NAME: HELD}


def twice(e):
    e.plugin_interval  # noqa: B018
    return [row(e)]


CONTROLS = {
    "standard error": {"on_rows": lambda: [row(estimate(HELD, None, variance=0.02))]},
    "estimate": {"on_rows": lambda: [row(estimate(HELD, None, value=0.51))]},
    "edited error": {"on_rows": lambda: [withheld(std_error=0.11)]},
    "coverage alone": {"on_rows": lambda: [shown(covered=0)]},
    "wrong coverage": {"on_rows": lambda: [withheld(covered=0)]},
    "limit not finite": {"on_rows": lambda: [withheld(ci_lower=float("nan"))]},
    "limit infinite before": {
        "on_rows": lambda: [withheld()],
        "off_rows": lambda: [shown(ci_lower=float("-inf"))],
    },
    "one limit": {"on_rows": lambda: [withheld(ci_lower=shown()["ci_lower"])]},
    "still a t": {"on_rows": lambda: [row(estimate(HELD, 25))]},
    "status shown": {"on_rows": lambda: [row(estimate(df=None))]},
    "other status": {
        "on_rows": lambda: [row(estimate("jackknife_refit_plugin", None))]
    },
    "level 80%": {"on_rows": lambda: [row(estimate(HELD, None, alpha=0.2))]},
    "level 80% before": {
        "on_rows": lambda: [withheld()],
        "off_rows": lambda: [row(estimate(alpha=0.2))],
    },
    "infinite truth": {
        "on_rows": lambda: [withheld(truth=float("inf"))],
        "off_rows": lambda: [shown(truth=float("inf"))],
    },
    "withheld before": {
        "on_rows": lambda: [withheld()],
        "off_rows": lambda: [row(estimate("jackknife_refit_plugin"))],
    },
    "no t before": {
        "on_rows": lambda: [withheld()],
        "off_rows": lambda: [
            row(estimate(df=None), ci_lower=0.5 - 0.1 * T18, ci_upper=0.5 + 0.1 * T18)
        ],
    },
    "rescaled row": {
        "on_rows": lambda: [withheld(estimate=1.0)],
        "off_rows": lambda: [shown(estimate=1.0)],
    },
    "row not from a read": {
        "on_rows": lambda: [dict(withheld(), estimand=OTHER)],
        "off_rows": lambda: [dict(shown(), estimand=OTHER)],
    },
    "swapped twins": {
        "on_rows": lambda: [withheld(), shown()],
        "off_rows": lambda: [shown(), withheld()],
    },
    "read twice": {"on_rows": lambda: twice(estimate(HELD, None))},
    "another output": {
        "on_rows": lambda: [row(estimate(HELD, None, name="b"))],
        "off_rows": lambda: [row(estimate(name="b"))],
    },
    "another study": {"on_rows": lambda: [withheld()], "slug": "longitudinal-mtp"},
    "band row": {
        "on_rows": lambda: [withheld(property=bands.S.FAMILY)],
        "off_rows": lambda: [shown(property=bands.S.FAMILY)],
    },
    "no flag": {"on_rows": lambda: [withheld()], "flag": False},
    "band family": {"on_rows": lambda: [withheld()], "family": bands.S.FAMILY},
    "band seen": {"on_rows": lambda: [withheld()], "band": True},
}


@pytest.mark.parametrize("case", CONTROLS.values(), ids=CONTROLS)
def test_controls(case):
    with pytest.raises(RuntimeError, match="Class A rows differ"):
        draw(**case)


def plan(tmp_path, **change):
    with open(replay.HERE / "follow-up.json") as f:
        value = dict(json.load(f), **change)
    (tmp_path / "follow-up.json").write_text(json.dumps(value))
    (tmp_path / "shards.csv").write_bytes((replay.HERE / "shards.csv").read_bytes())
    return patch.object(replay, "HERE", tmp_path)


def test_follow_up(tmp_path):
    with plan(tmp_path, first_run_cpu_seconds=100 * 3600.0):
        assert {s["study"] for s in replay.shards()} == worker.withheld.CLUSTERED
        assert len(replay.shards()) == 9
        assert replay.cap() == 60 * 3600


@pytest.mark.parametrize("spent", [None, 0, 160 * 3600])
def test_no_ledger(tmp_path, spent):
    with plan(tmp_path, first_run_cpu_seconds=spent), pytest.raises(AssertionError):
        replay.cap()


@pytest.mark.parametrize("studies", [[], ["longitudinal-mtp"]])
def test_other_studies(tmp_path, studies):
    with plan(tmp_path, studies=studies), pytest.raises(AssertionError):
        replay.shards()
