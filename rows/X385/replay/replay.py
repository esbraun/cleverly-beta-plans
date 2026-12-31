"""Frozen BASE replay. Use one shared local output volume on the runner."""

import csv
import gzip
import hashlib
import json
import math
import platform
import sqlite3
import subprocess
import sys
import time
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path

import holds

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "evidence" / "replay"
BASE = "edd7cb45c590c772503660c31868caca9dd77a6e"


def commit(path):
    return subprocess.check_output(
        ["git", "-C", path, "rev-parse", "HEAD"], text=True
    ).strip()


def stamp():
    root = Path(find_spec("cleverly").origin).resolve().parents[2]
    assert (root / "src/cleverly/__init__.py").resolve() == Path(
        find_spec("cleverly").origin
    ).resolve()
    assert Path(find_spec("tests").origin).resolve() == root / "tests/__init__.py"
    print(root.name + "/src/cleverly/__init__.py", flush=True)
    assert commit(root) == BASE
    for path in ("src", "tests/studies"):
        subprocess.run(
            ["git", "-C", root, "diff", "--quiet", "HEAD", "--", path], check=True
        )
    assert platform.python_version() == "3.13.7"
    deps = dict(
        line.split("==")
        for line in (HERE / "requirements.txt").read_text().splitlines()
    )
    assert all(version(k) == v for k, v in deps.items())
    files = [
        *HERE.glob("*.py"),
        HERE / "injection.diff",
        HERE / "requirements.txt",
        HERE.parent / "evidence-review/withheld-draws/withheld.py",
        HERE.parent / "evidence-review/sampled-gates/worst.py",
        HERE / "modules.txt",
        HERE / "shards.csv",
        HERE / "follow-up.json",
        HERE / "additions.csv",
        HERE.parent / "replay_gates.csv",
        HERE.parent / "replay_gates.py",
    ]
    return {
        "base": BASE,
        "plans": commit(HERE),
        "python": platform.python_version(),
        "versions": deps,
        "readers": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    }


def shards():
    with (HERE / "shards.csv").open() as f:
        jobs = list(csv.DictReader(f))
    return [s for s in jobs if s["study"] in follow()["studies"]]


def follow():
    """The studies and the CPU limit of this third run, fixed by the commit."""
    return json.loads((HERE / "follow-up.json").read_text())


def cap():
    return follow()["cpu_hours"] * 3600


def name(s):
    return s["study"] + "-" + s["start"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class Budget:
    """Precharge CPU slices. A crash leaves the last reservation charged."""

    def __init__(self):
        self.db = sqlite3.connect(
            OUT / "budget.sqlite", timeout=60, isolation_level=None
        )
        self.db.execute("create table if not exists cpu(n real)")
        self.limit = 0
        self.tick()

    def tick(self, finish=False):
        import math
        import resource

        now = time.process_time()
        if not finish and (OUT / "STOP").exists():
            raise holds.BudgetStop("review hold")
        if not finish and self.limit - now > 90:
            return
        self.db.execute("begin immediate")
        left = (
            cap()
            - (self.db.execute("select sum(n) from cpu").fetchone()[0] or 0)
            + self.limit
        )
        n = now if finish else min(math.floor(left), math.ceil(now) + 300)
        if not finish and (n - now < 90 or (OUT / "STOP").exists()):
            self.db.rollback()
            (OUT / "STOP").write_text("CPU budget or review hold\n")
            raise holds.BudgetStop("STOP budget or review hold")
        self.db.execute("insert into cpu values(?)", (n - self.limit,))
        self.db.commit()
        self.limit = n
        if not finish:
            resource.setrlimit(resource.RLIMIT_CPU, (n - 1, resource.RLIM_INFINITY))


def verify_keys(s, path, done):
    import streams
    import worker

    expected = {}
    for i, phase, key, seed, loop, rows in streams.binding(
        s["study"], int(s["start"]), int(s["end"])
    ):
        cells = tuple(sorted({(r["family"], r["cell"]) for r in rows}))
        token = (phase, i, cells)
        assert token not in expected
        expected[token] = json.loads(
            json.dumps(
                [worker.stable(key), seed, [] if phase else streams.outputs(loop, key)],
                default=worker.convert,
            )
        )
    assert len(expected) == done["keys"]
    pairs = 0
    with gzip.open(path, "rt", encoding="utf8") as f:
        for line in f:
            d = json.loads(line)
            token = d["primary"], d["index"], tuple(map(tuple, d["cells"]))
            assert d["study"] == s["study"] and token in expected
            assert expected.pop(token) == [d["key"], d["seed"], d["outputs"]], token
            assert not d.get("stop") and d["pair"] == ("off" in d)
            if "withheld" in d["on"]:
                import withheld
                from tests.studies.evidence import simultaneous

                assert d["flag"] and d["pair"] and d["on"]["rows"] == []
                assert d["on"]["withheld"]["status"] in withheld.RULE
                assert d["on"]["withheld"]["name"] and d["off"]["rows"]
                assert not any("failure" in d[side] for side in ("on", "off"))
                assert d["on"]["sample_seeds"] == d["off"]["sample_seeds"]
                assert all(
                    f != simultaneous.FAMILY for f, _ in d["cells"] + d["outputs"]
                )
            if any("earlier" in d.get(side, {}) for side in ("on", "off")):
                import withheld
                from cleverly._inference_status import supplies_inference
                from tests.studies.evidence import simultaneous

                assert s["study"] in withheld.EARLIER and d["pair"]
                assert all(
                    f != simultaneous.FAMILY for f, _ in d["cells"] + d["outputs"]
                )
                assert d["flag"] == bool(d["on"]["hits"])
                assert type(d["seed"]) is int
                for side in (d["on"], d["off"]):
                    earlier = side.get("earlier")
                    assert isinstance(earlier, list) and len(earlier) == 4
                    name, status, value, error = earlier
                    assert isinstance(name, str) and name
                    assert isinstance(status, str) and status not in withheld.RULE
                    assert not supplies_inference(status)
                    assert all(
                        type(x) in (int, float) and math.isfinite(x)
                        for x in (value, error)
                    )
                    assert not {"failure", "withheld", "band"}.intersection(side)
                    assert side["rows"] == side["bands"] == []
                    assert side.get("sample_seeds") == [d["seed"]]
                    assert type(side["sample_seeds"][0]) is int
                assert d["on"]["earlier"] == d["off"]["earlier"]
            pairs += d["pair"]
    assert not expected and pairs == done["pairs"]


def check(s, st):
    path = OUT / name(s)
    done = json.loads(path.with_suffix(".json").read_text())
    assert (
        done["stamp"] == st
        and done["keys"] == int(s["keys"])
        and done["sha256"] == digest(path.with_suffix(".jsonl.gz"))
    )
    verify_keys(s, path.with_suffix(".jsonl.gz"), done)
    print("COMPLETE", name(s), done["keys"], done["pairs"])


def execute(s, on, budget):
    import fcntl
    from contextlib import closing

    import inject

    path = OUT / name(s)
    with (
        path.with_suffix(".lock").open("a") as lock,
        closing(sqlite3.connect(path.with_suffix(".sqlite"))) as db,
    ):
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        st = stamp()
        if path.with_suffix(".json").exists():
            return check(s, st)
        db.execute("create table if not exists draws(id text primary key,data text)")
        db.execute("create table if not exists meta(stamp text)")
        if not db.execute("select count(*) from meta").fetchone()[0]:
            db.execute("insert into meta values(?)", (json.dumps(st),))
            db.commit()
        assert st == json.loads(db.execute("select stamp from meta").fetchone()[0])
        if on:
            inject.install()
        import worker

        inject.observe(on)
        try:
            n = worker.run(
                s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
            )
            assert n == int(s["keys"])
        except holds.BudgetStop:
            raise
        except Exception as exc:  # noqa: BLE001 - record the study error
            holds.record(OUT, s["study"], name(s) + (" screen" if on else " pair"), exc)
            return
        if on:
            return
        pairs = 0
        with gzip.open(path.with_suffix(".jsonl.gz"), "wt", encoding="utf8") as f:
            for key, data in db.execute("select id,data from draws order by id"):
                item = json.loads(data)
                assert not item.get("stop") and item["pair"] == ("off" in item)
                pairs += item["pair"]
                item["cells"] = json.loads(key)[3]
                f.write(json.dumps(item) + "\n")
        temp = path.with_suffix(".partial")
        temp.write_text(
            json.dumps(
                {
                    "stamp": st,
                    "keys": n,
                    "pairs": pairs,
                    "sha256": digest(path.with_suffix(".jsonl.gz")),
                },
                indent=2,
            )
            + "\n"
        )
        temp.replace(path.with_suffix(".json"))
        check(s, st)


def seal(jobs):
    return {
        "queue": digest(OUT / "queue.json"),
        "reduction": stamp(),
        "assessment": digest(OUT / "assessment.jsonl"),
        "shards": {name(s): digest((OUT / name(s)).with_suffix(".json")) for s in jobs},
    }


def run(jobs):
    OUT.mkdir(parents=True, exist_ok=True)
    for s in jobs:
        for stage in ("screen", "pair"):
            if (OUT / "STOP").exists():
                raise holds.BudgetStop("shared hold")
            if s["study"] in holds.stopped(OUT):
                break
            subprocess.run(
                [sys.executable, __file__, stage, s["study"], s["start"]], check=True
            )
    holds.report(OUT)


def main():
    if not __debug__:
        raise SystemExit("disable Python optimization")
    action, *args = sys.argv[1:]
    if (OUT / "STOP").exists():
        raise holds.BudgetStop("shared hold")
    if action in ("extend", "final"):
        if args:
            raise SystemExit(action + " takes no arguments")
        import extend

        extend.command(sys.modules[__name__], final=action == "final")
        return
    jobs = shards()
    if action == "list":
        for s in jobs:
            print(s["command"], "#", s["expected_hours"], "CPU-hours")
        print("# total", round(sum(float(s["expected_hours"]) for s in jobs), 3))
        return
    if args:
        jobs = [s for s in jobs if [s["study"], s["start"]] == args]
        assert len(jobs) == 1
    if action == "run":
        return run(jobs)
    if action in ("check", "reduce"):
        st = stamp()
        stops = holds.stopped(OUT)
        jobs = [s for s in jobs if s["study"] not in stops]
        for s in jobs:
            check(s, st)
        if action == "reduce":
            assert not args
            import extend
            import reduce_gates

            assert not (OUT / "STOP").exists()
            assert not (OUT / "extension.sqlite").exists()
            queue = reduce_gates.reduce(jobs, OUT, planner=extend.plan)
            stops = holds.stopped(OUT)
            jobs = [s for s in jobs if s["study"] not in stops]
            temp = OUT / "queue.partial"
            temp.write_text(json.dumps(queue), encoding="utf8")
            temp.replace(OUT / "queue.json")
            temp = OUT / "reduction.partial"
            temp.write_text(json.dumps(seal(jobs)))
            temp.replace(OUT / "reduction.json")
        holds.report(OUT)
        return
    (s,) = jobs
    assert action in ("screen", "pair")
    if s["study"] in holds.stopped(OUT):
        return holds.report(OUT)
    budget = Budget()
    try:
        execute(s, action == "screen", budget)
    finally:
        budget.tick(True)


if __name__ == "__main__":
    try:
        main()
    except holds.BudgetStop:
        holds.report(OUT)
        raise
