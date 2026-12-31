"""Small deterministic fixtures, exhaustive subset checks and interrupted extensions."""

import json
import math
import sqlite3
from itertools import combinations, product
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import cleverly
import extend
import numpy as np
import other_readers as other
import pandas as pd
import pytest
import reduce_gates as reduce
import sampled as s
from scipy.stats import t
from tests.studies import canonical_incremental_interventions as inc
from tests.studies import default_band_properties as bands
from tests.studies import learned_regimen_fold_covariance as lc
from tests.studies import projection_thin_cells as thin
from tests.studies import working_model_few_events as events
from tests.studies.evidence import property_failures as pf

print(Path(cleverly.__file__).resolve().parents[2].name)
E = np.array([2.0, -5.0, 1.0, 3.0, -2.0, 8.0, 0.0, -1.0])
SE = np.array([3.0, 1.0, 3.0, 5.0, 4.0, 6.0, 3.0, 2.0])
K = 2
ALL = [np.array(a) for a in combinations(range(len(E)), len(E) - K)]


def test_binary():
    for z in product((0.0, 1.0), repeat=6):
        x = np.array(z)
        counts = [sum(x[list(a)]) for a in combinations(range(6), 4)]
        assert [np.delete(x, c).sum() for c in s.binary_sets(x, K)] == [
            min(counts),
            max(counts),
        ]


def test_bias():
    c = t.ppf(0.995, len(E) - K - 1)
    for sign, cut in zip((1, -1), s.bias_sets(E, K, 0.99), strict=True):

        def end(x, sign=sign):
            return sign * x.mean() + c * x.std(ddof=1) / math.sqrt(len(x))

        assert end(np.delete(E, cut)) == pytest.approx(max(end(E[i]) for i in ALL))


def test_sd():
    for big, extreme in ((True, max), (False, min)):
        actual = np.delete(E, s.sd_set(E, K, big)).std()
        assert actual == pytest.approx(extreme(E[i].std() for i in ALL))


@pytest.mark.parametrize("rms", [True, False])
def test_ratio(rms):
    def value(i):
        numerator = np.sqrt((SE[i] ** 2).mean()) if rms else SE[i].mean()
        return numerator / E[i].std(ddof=1)

    cases = [value(i) for i in ALL]
    sets = s.ratios(E, SE, K, rms)
    assert sets is not None
    assert [value(np.delete(np.arange(len(E)), r)) for r in sets] == pytest.approx(
        [min(cases), max(cases)]
    )


def test_cycle():
    with patch.object(s.worst, "ratio", return_value=(np.arange(K), False)):
        assert s.ratios(E, SE, K) is None


def test_displacement():
    b = E + SE
    lower = s.displacement(E, b, K)
    assert lower == pytest.approx(
        min(SE[i].mean() for i in ALL) / max(E[i].std(ddof=1) for i in ALL)
    )
    assert all(lower <= abs((b[i] - E[i]).mean()) / E[i].std(ddof=1) for i in ALL)
    assert s.displacement(E, E + SE - 3, K) == 0


@pytest.mark.parametrize("spread", [False, True])
def test_ladder(spread):
    ctx = SimpleNamespace(record=SimpleNamespace(truth_varies_by_replicate=False))
    frames = {
        n: pd.DataFrame({"n": n, "estimate": E * n, "truth": 0.0, "std_error": SE * n})
        for n in (2, 8)
    }

    def slope(x):
        lo, hi = [
            g.estimate.std() if spread else g.std_error.mean()
            for _, g in x.groupby("n")
        ]
        return math.log(hi / lo) / math.log(4)

    expected = [
        slope(pd.concat([frames[2].iloc[i], frames[8].iloc[j]]))
        for i, j in product(ALL, repeat=2)
    ]
    assert [
        slope(x) for x in s.ladder_sets(ctx, frames, {2: K, 8: K}, spread)
    ] == pytest.approx([max(expected), min(expected)])


def test_width():
    a = E + 10
    cut = other.max_fraction(a, SE, K)
    assert np.delete(a, cut).sum() / np.delete(SE, cut).sum() == pytest.approx(
        max(a[i].sum() / SE[i].sum() for i in ALL)
    )


def band(hits, k, exact=False):
    x = pd.DataFrame(
        {
            "property": "simultaneous_coverage",
            "cell": "x__simultaneous_band",
            "covered": np.arange(2400) < hits,
            "replicate": np.arange(2400),
        }
    )
    row = pd.Series(
        {
            "property": x.property.iloc[0],
            "cell": x.cell.iloc[0],
            "role": "positive",
            "replicates": 2400,
            "coverage": hits / 2400,
            "coverage_ci_lower": 0.0,
            "coverage_ci_upper": 1.0,
        }
    )
    ctx = pf.Context(bands.STUDY, x, row.to_frame().T)
    return s.properties(ctx, bands, row, {(row["property"], row.cell): k}, exact)


def test_closed():
    result = {"row": {"study": "default-simultaneous-bands"}}
    assert math.ceil(reduce.upper(0, 400) * 2000) == 23
    assert reduce.decide(result, (True, *band(2280, 23))) == "closed"
    assert result["miss"] and result["omit"]


def test_open():
    result = {"row": {"study": "default-simultaneous-bands"}}
    assert reduce.decide(result, (True, *band(2250, 23))) == "step 2"
    assert result["miss"] is False
    assert (
        reduce.decide(result, (True, *band(2250, set(range(10)) | {2300}, True)), True)
        == "could turn"
    )
    assert (
        reduce.decide(result, (True, *band(2250, set(range(2300, 2320)), True)), True)
        == "closed"
    )


def test_red_summary():
    summary = pd.read_csv(bands.STUDY.artifacts / "properties.csv")
    row = summary.loc[(summary.role == "positive") & ~summary.passed].iloc[0]
    assert s.binary(bands.STUDY, bands, summary, row, 2) == [False, False]


def test_red():
    result = {"row": {"study": "default-simultaneous-bands"}}
    assert reduce.decide(result, (False, *band(2335, 20))) == "red"
    assert result["green_readings"] == ["miss"] and not result["omit"]


def test_paired():
    rec = inc.STUDY
    scenario, estimand = next(iter(rec.paired_cells()))
    rows = pd.DataFrame(
        [
            {
                "scenario": scenario,
                "estimand": estimand,
                "implementation": arm,
                "replicate": i,
                "estimate": E[i] + (arm == rec.reference) * SE[i],
                "covered": 1,
            }
            for arm in (rec.implementation, rec.reference)
            for i in range(len(E))
        ]
    )
    study = SimpleNamespace(record=rec, primary_rows=rows, details={})
    r = {"family": scenario, "cell": estimand, "before": "True"}
    seen = []

    def capture(_, x):
        seen.append(x)
        return SimpleNamespace(passed=True, paired_similarity=True)

    with patch.object(other, "pair_read", capture):
        assert other.paired(study, r, K, False) == (True, None, None)
        assert other.paired(study, r, {1, 4}, True) == (True, True, True)
    assert len(seen) == 4
    for x, cut in zip(
        seen[:2], s.bias_sets(-SE, K, rec.margins.confidence_level), strict=True
    ):
        assert set(x.replicate) == set(range(len(E))) - set(cut)
    assert len(seen[-1]) == 12 and not seen[-1].replicate.isin([1, 4]).any()
    assert (seen[-2].covered == 0).sum() == 2


def test_regimen():
    n = 200
    x = pd.DataFrame(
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
    assert other.regimen(lc, x, "primary", "missing", 5) == (True, False, True)


def test_thin():
    name = "rows_ltmle__one__corrected"
    plain = "rows_ltmle__one__first_order"
    x = pd.DataFrame(
        {
            "replicate": np.tile(np.arange(10), 2),
            "cell": [name] * 10 + [plain] * 10,
            "width": [0.8] + [1.01] * 9 + [1.0] * 10,
            "covered": 1,
        }
    )
    assert other.thin(thin, x, name, 1) == (True, True, False)


def test_events():
    name = "loss_confounded__d__kept"
    n = events.LOSS_SAMPLE
    x = pd.DataFrame(
        {
            "property": events.FAMILY,
            "cell": [name] * n + [name.replace("kept", "today")] * n,
            "replicate": np.tile(np.arange(n), 2),
            "withheld": 0,
        }
    )
    assert other.working(events, x, name, 25) == (True, False, False)


def extension(tmp_path, mode):
    db = sqlite3.connect(":memory:")
    extend.checkpoint(db, {"version": 1})
    with pytest.raises(AssertionError):
        extend.checkpoint(db, {"version": 2})
    slug = "default-simultaneous-bands"
    source = {"primary": False, "cell": ["p", "x"]}
    items = [
        {
            "row": {"study": slug, "gate": "property"},
            "sources": [source],
            "state": "step 2",
        }
        for _ in range(2)
    ]
    tasks = {
        "one": {
            "study": slug,
            "seconds": 1.1,
            "count": 3,
            "flags": [0],
            "cells": [[False, "p", "x"]],
        }
    }
    calls = []

    def keys(*_):
        for i in range(400, 403):
            yield "one", i, i, 123, None

    def fit(key, _):
        calls.append(key)
        return {"flag": key == 401}

    def read(self, r, loss, exact):
        assert exact and loss == {("p", "x"): {0, 401}}
        return True, mode != "fail", True

    budget = SimpleNamespace(tick=lambda: None)
    with (
        patch.object(extend, "registered", keys),
        patch.object(extend, "fit", fit),
        patch.object(s.Study, "read", read),
        patch.object(
            extend, "available", lambda b: 50 if mode == "cap" and calls else 200
        ),
    ):
        if mode == "cap":
            with pytest.raises(SystemExit):
                extend.finish(db, items, tasks, tmp_path, budget)
            assert calls == [400] and items[0]["price_cpu_hours"] == pytest.approx(
                2 * 1.1 / 3600
            )
            assert items[1]["state"] == "unresolved"
            for a in items:
                a["state"] = "step 2"
            mode = "resume"
        if mode == "fail":
            with pytest.raises(RuntimeError, match="could turn"):
                extend.finish(db, items, tasks, tmp_path, budget)
        else:
            extend.finish(db, items, tasks, tmp_path, budget)
    assert calls == [400, 401, 402]
    final = [
        json.loads(line)
        for line in (tmp_path / "extended.jsonl").read_text().splitlines()
    ]
    assert [a["state"] for a in final] == (
        ["could turn", "step 2"] if mode == "fail" else ["closed", "closed"]
    )


def test_cap(tmp_path):
    extension(tmp_path, "cap")


def test_fail(tmp_path):
    extension(tmp_path, "fail")


def test_rejection():
    x = pd.DataFrame(
        {
            "covered": np.zeros(10),
            "rejected": np.arange(10) < 7,
            "replicate": np.arange(10),
        }
    )
    c = pf.proportion_clause(
        "test", statistic="S3", judge=pf.floor_judge(lambda _: 0.1), applies=pf.every
    )
    ctx = pf.Context(bands.STUDY, x, pd.DataFrame())
    row = pd.Series({"replicates": 10, "rejection_rate": 0.7, "failed_replicates": 0})
    assert s.proportion(c, ctx, row, x, 3, None) == (False, True)
    assert s.proportion(c, ctx, row, x, 0, {7, 8, 9}) == (True, True)


def test_linked_exact():
    c = pf.displacement_clause(
        "shift", column="displacement", labels=("x",), arms=("a", "b"), threshold=0.5
    )
    x = pd.DataFrame(
        {
            "property": "f",
            "cell": ["x__a"] * 5 + ["x__b"] * 5,
            "replicate": [0, 1, 2, 3, 4] * 2,
            "estimate": [0.0, 1.0, 2.0, 3.0, 4.0, 0.0, 11.0, 2.0, 3.0, 4.0],
            "truth": 0.0,
            "requested_replicates": 5,
            "failed_replicates": 0,
        }
    )
    ctx = pf.Context(bands.STUDY, x, pd.DataFrame())
    row = pd.Series({"property": "f", "cell": "x__a", "displacement": 1.0})
    assert not s.linked(c, ctx, row, {("f", a): {1} for a in x.cell.unique()}, True)
    assert s.linked(c, ctx, row, {("f", a): {2} for a in x.cell.unique()}, True)


def test_original_ids():
    from tests.studies import learned_rule_ovb_limits_properties as ovb

    study = s.Study(SimpleNamespace(STUDY=ovb.STUDY), ovb)
    study.raw = pd.DataFrame(
        {
            "property": "f",
            "cell": "x",
            "replicate": [0, 1, 2],
            "refusal": ["", "refused", ""],
            "requested_replicates": 3,
        }
    )
    x = study.ctx.rows
    assert x.replicate.tolist() == [0, 1]
    assert s.flagged(x, {2}).tolist() == [False, True]


def test_queue(tmp_path):
    import gzip

    sources = [{"primary": False, "cell": ["p", c]} for c in "ab"]
    a = [
        {"row": {"study": "s"}, "state": "step 2", "sources": [src]} for src in sources
    ]
    a.append({"row": {"study": "other"}, "state": "red"})
    with gzip.open(tmp_path / "s-0.jsonl.gz", "wt") as f:
        for i in range(400):
            d = {
                "primary": False,
                "cells": [src["cell"] for src in sources],
                "known": False,
                "index": i,
                "flag": i == 23,
                "on": {"cpu": 2},
            }
            f.write(json.dumps(d) + "\n")

    def keys(slug, lookup):
        assert slug == "s" and len(lookup) == 2
        for i in range(400, 403):
            yield lookup[False, "p", "a"], i

    with patch.object(extend, "registered", keys):
        (task,) = extend.plan(a, [{"study": "s", "start": "0"}], tmp_path).values()
    assert task["count"] == 3 and task["flags"] == [23] and task["seconds"] == 2


def test_order(tmp_path):
    db = sqlite3.connect(":memory:")
    extend.checkpoint(db, {})
    tasks = {
        key: {
            "study": "s",
            "seconds": price,
            "count": 100 if key == "c" else 1,
            "flags": [],
            "cells": [[False, "p", key]],
        }
        for key, price in [("a", 3), ("b", 2), ("c", 5)]
    }
    calls = []

    def keys(slug, lookup):
        (token,) = lookup.values()
        assert token != "c"
        for i in range(400, 400 + tasks[token]["count"]):
            yield token, i, i, 0, None

    def fit(*_):
        calls.append(1)
        return {"flag": False}

    with (
        patch.object(extend, "registered", keys),
        patch.object(extend, "fit", fit),
        patch.object(extend, "available", lambda _: 150),
    ):
        extend.finish(db, [], tasks, tmp_path, SimpleNamespace(tick=lambda: None))
    assert [r[0] for r in db.execute("select stream from flags order by rowid")] == [
        "b",
        "a",
    ]
    assert len(calls) == 2


def test_separate_clauses():
    record = inc.STUDY
    key = (record.implementation, *next(iter(record.paired_cells())))
    x = pd.DataFrame(
        {
            "replicate": np.arange(len(E)),
            "truth": 0.0,
            "inference_estimate": E,
            "std_error": SE,
            "inference_scale": "identity",
            "covered": [0, 1] * 4,
        }
    )
    calls = []

    def read(args):
        _, frame, rkey, seed = args
        assert rkey == key and seed == s.stream_seed(record, "performance", *key)
        calls.append(tuple(frame.replicate))
        return {
            "passed": True,
            "bias_equivalent": True,
            "se_calibrated": True,
            "coverage_valid": True,
        }

    with patch.object(s.performance, "_cell", read):
        assert s.primary(record, x, key, K, False) == (True, True)
    cuts = (
        s.bias_sets(E, K, record.margins.confidence_level)
        + s.ratios(E, SE, K)
        + s.binary_sets(x.covered.to_numpy(float), K)
    )
    assert calls[1:] == [tuple(np.delete(np.arange(len(x)), cut)) for cut in cuts]


def test_real_pair():
    record = inc.STUDY
    sc, est = next(iter(record.paired_cells()))
    e = np.sin(np.arange(100))
    x = pd.DataFrame(
        {
            "implementation": np.repeat([record.implementation, record.reference], 100),
            "scenario": sc,
            "estimand": est,
            "truth": 0.0,
            "estimate": np.tile(e, 2),
            "inference_estimate": np.tile(e, 2),
            "std_error": 0.7,
            "n": 2000,
            "inference_scale": "identity",
            "replicate": np.tile(np.arange(100), 2),
            "covered": 1,
        }
    )
    assert other.pair_read(record, x).passed


def test_budget(tmp_path):
    import sys

    import replay

    calls = []
    limits = SimpleNamespace(
        setrlimit=lambda *args: calls.append(args), RLIMIT_CPU=0, RLIM_INFINITY=-1
    )
    with (
        patch.dict(sys.modules, resource=limits),
        patch.object(replay, "OUT", tmp_path),
        patch.object(replay.time, "process_time", return_value=10),
    ):
        b = replay.Budget()
        assert calls and extend.available(b) == 160 * 3600 - 10
        b.tick(True)
        assert b.db.execute("select sum(n) from cpu").fetchone()[0] == 10
        b.db.close()


def test_replicate_width():
    from tests.studies import replicate_thin_projections as m

    name = "ltmle_jkn__one__corrected"
    x = pd.DataFrame(
        {
            "replicate": np.tile(np.arange(10), 2),
            "cell": [name] * 10 + [name.replace("corrected", "first_order")] * 10,
            "width": [0.8] + [1.01] * 9 + [1.0] * 10,
            "covered": 1,
        }
    )
    assert other.thin(m, x, name, 1) == (True, True, False)


def test_sealed_reduction(tmp_path):
    import replay

    with (
        patch.object(replay, "OUT", tmp_path),
        patch.object(replay, "stamp", return_value={"plans": "reduction"}),
    ):
        (tmp_path / "queue.json").write_text("{}")
        assessment = tmp_path / "assessment.jsonl"
        assessment.write_text("one")
        first = replay.seal([])
        assert (
            first["runs"] == replay.RUN_COMMIT
            and first["reduction"]["plans"] == "reduction"
        )
        assessment.write_text("two")
        assert first != replay.seal([])
        assessment.write_text("one")
        (tmp_path / "queue.json").write_text('{"extra":1}')
        assert first != replay.seal([])


def test_pipeline(tmp_path):
    import gzip

    import streams

    slug = bands.STUDY.slug
    q = ["simultaneous_coverage", "x__simultaneous_band"]
    row = {
        "study": slug,
        "family": q[0],
        "cell": q[1],
        "draws": "2400",
        "before": "True",
        "stream": "key 1",
        "role": "positive",
        "gate": "property",
        "class": "B",
    }
    jobs = [{"study": slug, "start": "0"}]
    with gzip.open(tmp_path / (slug + "-0.jsonl.gz"), "wt") as f:
        for i in range(400):
            d = {
                "primary": False,
                "cells": [q],
                "known": False,
                "index": i,
                "flag": False,
                "on": {"cpu": 1, "bands": [], "rows": []},
            }
            f.write(json.dumps(d) + "\n")
    x = pd.DataFrame(
        {
            "property": q[0],
            "cell": q[1],
            "covered": np.arange(2400) < 2250,
            "replicate": np.arange(2400),
        }
    )
    summary = pd.DataFrame(
        [
            {
                "property": q[0],
                "cell": q[1],
                "role": "positive",
                "replicates": 2400,
                "passed": True,
                "coverage": 2250 / 2400,
                "coverage_ci_lower": 0.92,
                "coverage_ci_upper": 0.95,
            }
        ]
    )
    ctx = pf.Context(bands.STUDY, x, summary)

    def keys(slug, lookup):
        for i in (400, 401):
            yield lookup[False, *q], i, i, i, None

    with (
        patch.object(streams, "modules", {slug: streams.modules[slug]}),
        patch.object(streams, "gates", lambda: [row]),
        patch.object(s.Study, "ctx", ctx),
        patch.object(s.Study, "raw", x),
        patch.object(extend, "registered", keys),
    ):
        reduce.reduce(jobs, tmp_path)
        a = extend.load_items(tmp_path)
        assert a[0]["loss"] == 28 and a[0]["state"] == "step 2"
        tasks = json.loads(json.dumps(extend.plan(a, jobs, tmp_path)))
        db = sqlite3.connect(":memory:")
        extend.checkpoint(db, {"stamp": 1})
        with (
            patch.object(extend, "fit", lambda key, loop: {"flag": key == 400}),
            patch.object(extend, "available", lambda _: 100),
        ):
            extend.finish(db, a, tasks, tmp_path, SimpleNamespace(tick=lambda: None))
        assert a[0]["state"] == "closed" and a[0]["exact_flags"] == {"/".join(q): [400]}


def test_parts(tmp_path):
    names = [
        "property-replicates.part-001.parquet",
        "property-replicates.part-002.parquet",
    ]
    (tmp_path / "manifest.json").write_text(
        json.dumps({"sha256": dict.fromkeys(names, "")})
    )
    first = pd.DataFrame({"cell": ["a", "a", "other"], "replicate": [1, 0, 0]})
    first.to_parquet(tmp_path / names[0], index=False)
    with pytest.raises(ValueError, match="parts"):
        other.target_rows(tmp_path, ("a", "b"))
    first.assign(cell=["b", "b", "other"]).to_parquet(tmp_path / names[1], index=False)
    x = other.target_rows(tmp_path, ("a", "b"))
    assert x.cell.tolist() == ["a", "a", "b", "b"]
    assert x.replicate.tolist() == [1, 0, 1, 0]


def test_primary_regimen():
    rec = lc.STUDY
    attempts = pd.DataFrame(
        {
            "replicate": np.arange(200),
            "property": "primary",
            "cell": "primary",
            "shown": True,
            "status": "ok",
            "corrected": True,
            "fallback": False,
            "covered": 1,
            "plugin": 1,
            "cause": "",
            "truth": 0.0,
            "estimate": np.sin(np.arange(200)),
            "std_error": 0.7,
        }
    )
    primary = attempts[
        ["replicate", "std_error", "covered", "estimate", "truth"]
    ].assign(
        implementation=rec.implementation,
        scenario=lc.PRIMARY_SCENARIO,
        estimand=rec.scenarios[lc.PRIMARY_SCENARIO][0],
        inference_scale="identity",
        inference_estimate=attempts.estimate,
    )
    study = SimpleNamespace(m=lc, record=rec, raw=attempts, primary_rows=primary)
    assert other.primary_regimen(study, "coverage", 20) == (True, False, True)
    with patch.object(
        other.performance, "_cell", wraps=other.performance._cell
    ) as reader:
        assert other.primary_regimen(study, "se ratio", 20)[0]
        key = (rec.implementation, lc.PRIMARY_SCENARIO, primary.estimand.iloc[0])
        assert reader.call_args.args[0][3] == s.stream_seed(rec, "performance", *key)
    assert other.primary_regimen(study, "insufficient intervals", 20) == (
        True,
        True,
        True,
    )
    study.raw = attempts.iloc[:-1]
    with pytest.raises(AssertionError):
        other.primary_regimen(study, "insufficient intervals", 20)
