"""Complete only the screens requested by the sealed first reduction."""

import gzip
import json
import sqlite3
import time
import warnings
from collections import defaultdict
from contextlib import closing, contextmanager
from importlib import import_module
from unittest.mock import patch

import holds
import inject
import worker
from worker import withheld


class EstimateReads(dict):
    """BASE fills this sink with the codes read by each target of one TMLE build."""

    def __init__(self):
        super().__init__()
        self.hits = set()


@contextmanager
def track_hits(slug):
    """Keep the intermediate level and stratum when names repeat within a draw."""
    affected = set()
    if slug not in withheld.EARLIER:
        yield affected
        return

    tm = import_module("cleverly.estimators.tmle")
    build = tm.TMLE._estimates_for

    def estimates(self, data, *args, **kw):
        reads = EstimateReads()
        token = tm.READS_SINK.set(reads)
        try:
            result = build(self, data, *args, **kw)
        finally:
            tm.READS_SINK.reset(token)
        if reads.hits:
            index = kw.get("index")
            for name in result:
                if reads.hits.intersection(reads[name]):
                    if index is not None:
                        label = data.stratum_label(data.strata[index[0]])
                        name = tm.stratum_alias(name, label)
                    affected.add((kw.get("intermediate_value"), name))
        return result

    with patch.object(tm.TMLE, "_estimates_for", estimates):
        yield affected


def collision(affected, name, exc):
    if not any(target == name for _, target in affected):
        return False
    if (None, name) in affected:
        return True
    # In the levels composition, measured reads the same names at each z.
    tb = exc.__traceback__
    while tb:
        if tb.tb_frame.f_code.co_name == "measured":
            return (tb.tb_frame.f_locals["z"], name) in affected
        tb = tb.tb_next
    raise RuntimeError(f"Missing intermediate level for {name}")


def probe_codes(arms, *args, **kw):
    """Save X385 hits before restoring the arm reads used by BASE."""
    from cleverly.targets.base import READS_SINK

    arms(*args, **kw)
    if kw.get("hits") is not None:
        reads = READS_SINK.get()
        if isinstance(reads, EstimateReads):
            reads.hits.update(kw["hits"])
        kw["hits"].clear()
    return arms(*args, **dict(kw, outcome=None, hits=None))


def observe_only():
    """Run BASE status decisions. Retain the frozen probes as side effects only."""
    inject.install()
    inject.observe(True)
    from importlib.machinery import SourceFileLoader

    import cleverly._model_scope as scope
    import cleverly.longitudinal.estimator as e
    import cleverly.longitudinal.sequential as seq

    import bands

    # The loader sees the untouched file, including BASE's final-outcome scale.
    original = SourceFileLoader(seq.__name__, seq.__file__).get_code(seq.__name__)
    from types import CodeType, FunctionType

    (code,) = [
        c
        for c in original.co_consts
        if isinstance(c, CodeType) and c.co_name == "constant_last_outcome"
    ]
    seq.constant_last_outcome = e.constant_last_outcome = FunctionType(code, vars(seq))
    tm = import_module("cleverly.estimators.tmle")
    ip = import_module("cleverly.estimators.iptw")
    levels, arms, support = e._level_details, tm._arms_read_by_code, scope._row_support

    def probe(*args, **kw):
        levels(*args, **kw)
        return ()

    def codes(*args, **kw):
        return probe_codes(arms, *args, **kw)

    def load(*args, **kw):
        groups, loaded, failed = support(*args, **kw)
        loaded[:, :, failed] = False
        return groups, loaded, failed & False

    def joint(result, truth, names, **kw):
        if any(result[n].inference == bands.STATUS for n in names):
            bands.joint(result, truth, names, **kw)
        return bands.original(result, truth, names, **kw)

    e._level_details = probe
    tm._arms_read_by_code = ip._arms_read_by_code = codes
    scope._row_support = load
    bands.S.joint_coverage_rows = joint


def fit(slug, key, loop):
    from tests.studies.evidence.replication import recordable

    import bands

    inject.flags.clear()
    inject.availability.clear()
    bands.observations.clear()
    with (
        track_hits(slug) as affected,
        worker.seeds() as seen,
        warnings.catch_warnings(),
    ):
        warnings.simplefilter("ignore")
        try:
            x = loop["draw"](key) if loop["draw"] else None
            loop["fit_one"](key, x)
        except Exception as exc:
            older = withheld.earlier(slug, exc)
            if older and collision(affected, older[0], exc):
                raise RuntimeError(
                    f"{slug} draw {key!r}: X385 hit on earlier refusal {older[0]}"
                ) from exc
            if older and not bands.observations:
                return {
                    "flag": bool(inject.flags),
                    "hits": sorted(set(inject.flags)),
                    "earlier": older,
                    "seeds": seen,
                }
            if isinstance(exc, AssertionError) or not recordable(exc):
                raise
            return {
                "flag": True,
                "failure": type(exc).__name__ + " " + str(exc),
                "seeds": seen,
            }
    return {
        "flag": bool(inject.flags or bands.observations),
        "hits": sorted(set(inject.flags)),
        "bands": list(bands.observations),
        "seeds": seen,
    }


def source_id(phase, cell):
    return phase, *cell


def registered(slug, lookup):
    import streams

    # Only bypass binding's 400-index cutoff. Keep every original key and seed.
    rows = [
        dict(r, state="extension") if r["state"] == "wait" else r
        for r in streams.gates()
        if r["study"] == slug
    ]
    with patch.object(streams, "gates", lambda: iter(rows)):
        for i, phase, key, seed, loop, cells in streams.binding(slug, 400, 2**63):
            names = {
                lookup[phase, *q]
                for q in (
                    [(r["family"], r["cell"]) for r in cells]
                    + ([] if phase else streams.outputs(loop, key))
                )
                if (phase, *q) in lookup
            }
            if names:
                (token,) = names
                yield token, i, key, seed, loop


def load_items(out):
    return [
        json.loads(line)
        for line in (out / "assessment.jsonl").read_text(encoding="utf8").splitlines()
    ]


def plan(assessment, jobs, out):
    wanted = defaultdict(set)
    for a in assessment:
        if a["state"] == "step 2":
            wanted[a["row"]["study"]].update(
                source_id(s["primary"], s["cell"]) for s in a["sources"]
            )
    tasks = {}
    for slug, targets in wanted.items():
        keys = {}
        for job in jobs:
            if job["study"] != slug:
                continue
            with gzip.open(out / (slug + "-" + job["start"] + ".jsonl.gz"), "rt") as f:
                for line in f:
                    d = json.loads(line)
                    cells = sorted(
                        targets.intersection(
                            source_id(d["primary"], c)
                            for c in d["cells"] + d.get("outputs", [])
                        )
                    )
                    if not cells:
                        continue
                    token = json.dumps([slug, *cells[0]])
                    task = tasks.setdefault(
                        token,
                        {
                            "study": slug,
                            "cells": cells,
                            "screen": [],
                            "flags": [],
                            "cpu": 0.0,
                            "count": 0,
                        },
                    )
                    assert task["cells"] == cells and not d["known"]
                    for cell in cells:
                        assert keys.setdefault(cell, token) == token
                    task["screen"].append(d["index"])
                    task["cpu"] += d["on"]["cpu"]
                    if d["flag"]:
                        task["flags"].append(d["index"])
        assert targets == keys.keys()
        for token, i, *_ in registered(slug, keys):
            task = tasks[token]
            assert i == 400 + task["count"]
            task["count"] += 1
    for task in tasks.values():
        n = len(task["screen"])
        assert sorted(task.pop("screen")) == list(range(n)) and (
            n == 400 or not task["count"]
        )
        task["seconds"] = max(1.1, task.pop("cpu") / n)
        task["price_cpu_hours"] = task["seconds"] * task["count"] / 3600
    return tasks


def available(budget):
    used = budget.db.execute("select sum(n) from cpu").fetchone()[0]
    import replay

    return replay.cap() - used + budget.limit - time.process_time()


def export(out, items):
    stops = holds.stopped(out)
    temp = out / "extended.partial"
    with temp.open("w", encoding="utf8", newline="\n") as f:
        for a in items:
            if a["row"]["study"] in stops:
                continue
            f.write(json.dumps(a, default=worker.convert) + "\n")
    temp.replace(out / "extended.jsonl")


def checkpoint(db, stamp):
    db.execute("create table if not exists meta(stamp text)")
    db.execute(
        "create table if not exists flags(stream text,i integer,data text,primary key(stream,i))"
    )
    saved = db.execute("select stamp from meta").fetchone()
    if saved:
        assert json.loads(saved[0]) == stamp
    else:
        db.execute("insert into meta values(?)", (json.dumps(stamp),))
        db.commit()


class Unresolved(SystemExit):
    """The final report has priced open streams."""


def finish(db, items, tasks, out, budget, *, final=False):
    import streams
    from reduce_gates import decide
    from sampled import Study

    owners = {
        (v["study"], *cell): token for token, v in tasks.items() for cell in v["cells"]
    }
    waiting = {}
    for j, a in enumerate(items):
        if a["state"] == "step 2":
            waiting[j] = {
                tuple(s["cell"]): owners[a["row"]["study"], s["primary"], *s["cell"]]
                for s in a["sources"]
            }

    def price(token):
        task = tasks[token]
        done = db.execute(
            "select count(*) from flags where stream=?", (token,)
        ).fetchone()[0]
        return (task["count"] - done) * task["seconds"]

    stops = holds.stopped(out)
    completed = {}
    for token in sorted(tasks, key=lambda t: (price(t), t)):
        task = tasks[token]
        slug = task["study"]
        due = price(token)
        if slug in stops or (due and (budget is None or due > available(budget))):
            continue
        lookup = {tuple(cell): token for cell in task["cells"]}
        if task["count"] or final:
            count = 0
            for _, i, key, seed, loop in registered(slug, lookup):
                assert i == 400 + count
                count += 1
                saved = db.execute(
                    "select data from flags where stream=? and i=?", (token, i)
                ).fetchone()
                if saved:
                    old = json.loads(saved[0])
                    assert [old["key"], old["seed"]] == json.loads(
                        json.dumps([worker.stable(key), seed], default=worker.convert)
                    )
                    continue
                assert budget is not None and not final
                if available(budget) < max(91, due):
                    break
                budget.tick()
                try:
                    data = dict(key=worker.stable(key), seed=seed, **fit(slug, key, loop))
                except Exception as exc:  # noqa: BLE001 - record the study error
                    holds.record(out, slug, "extend", f"{token} {i} {exc!r}")
                    stops = holds.stopped(out)
                    break
                db.execute(
                    "insert into flags values(?,?,?)",
                    (token, i, json.dumps(data, default=worker.convert)),
                )
                db.commit()
                due -= task["seconds"]
        if slug in stops or price(token):
            continue
        if final:
            assert count == task["count"]
        ids = set(task["flags"])
        for i, data in db.execute("select i,data from flags where stream=?", (token,)):
            if json.loads(data)["flag"]:
                ids.add(i)
        completed[token] = ids
        study = None
        for j, sources in list(waiting.items()):
            if not all(t in completed for t in sources.values()):
                continue
            a = items[j]
            if a["row"]["study"] != slug:
                continue
            try:
                study = study or Study(
                    *(
                        import_module("tests.studies." + m)
                        for m in streams.modules[slug]
                    )
                )
                loss = {q: completed[t] for q, t in sources.items()}
                a["exact_flags"] = {"/".join(q): sorted(ids) for q, ids in loss.items()}
                a["state"] = decide(a, study.read(a["row"], loss, True), exact=True)
                del waiting[j]
                if a["state"] != "closed":
                    raise RuntimeError("exact gate " + a["state"] + " " + str(a["row"]))
            except Exception as exc:  # noqa: BLE001 - record the study error
                holds.record(out, slug, "exact", repr(exc))
                stops = holds.stopped(out)
                break
        export(out, items)
    for j, sources in waiting.items():
        if items[j]["row"]["study"] in stops:
            continue
        prices = {
            t: price(t) / 3600 for t in sorted(set(sources.values()) - completed.keys())
        }
        items[j].update(
            state="unresolved",
            stream_prices=prices,
            price_cpu_hours=sum(prices.values()),
        )
    export(out, items)
    holds.report(out)
    if final and stops:
        raise SystemExit(
            "Stopped studies have no verdict. See *.stop and extended.jsonl"
        )
    if any(a["state"] == "unresolved" for a in items):
        raise Unresolved("Unresolved gates with prices in extended.jsonl")


def command(driver, *, final=False):
    import fcntl

    out = driver.OUT
    assert (out / "budget.sqlite").is_file()
    if final:
        assert (out / "extension.sqlite").is_file()
    with (
        (out / "extension.lock").open("a") as lock,
        closing(sqlite3.connect(out / "extension.sqlite")) as db,
    ):
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (out / "STOP").exists():
            raise RuntimeError("review hold")
        stops = holds.stopped(out)
        jobs = [
            s
            for s in driver.shards()
            if stops.get(s["study"], {}).get("stage", "extend") in ("extend", "exact")
        ]
        st = driver.stamp()
        # The reduction has already checked every key. Verify that its exact
        # inputs and queue survived the transfer before starting the probes.
        for s in jobs:
            path = out / driver.name(s)
            done = json.loads(path.with_suffix(".json").read_text())
            assert done["stamp"] == st
            assert done["sha256"] == driver.digest(path.with_suffix(".jsonl.gz"))
        seal = driver.seal(jobs)
        assert json.loads((out / "reduction.json").read_text()) == seal
        checkpoint(db, seal)
        items = load_items(out)
        tasks = json.loads((out / "queue.json").read_text(encoding="utf8"))
        with closing(sqlite3.connect(out / "budget.sqlite")) as ledger:
            used = ledger.execute("select sum(n) from cpu").fetchone()[0]
        assert used and used > 0
        if final:
            assert db.execute("select 1 from finished").fetchone()
            return finish(db, items, tasks, out, None, final=True)
        db.execute("create table if not exists finished(done integer)")
        if db.execute("select 1 from finished").fetchone():
            return holds.report(out)
        budget = None
        try:
            if tasks and driver.cap() - used - time.process_time() >= 91:
                budget = driver.Budget()
                observe_only()
            try:
                finish(db, items, tasks, out, budget)
            except Unresolved as exc:
                # A priced unresolved gate is carried into the mandatory second reduction.
                print(exc)
            db.execute("insert into finished values(1)")
            db.commit()
        finally:
            if budget:
                budget.tick(True)
