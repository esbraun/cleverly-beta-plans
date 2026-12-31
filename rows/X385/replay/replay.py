"""Frozen BASE replay. Use one shared local output volume on the runner."""

import csv, gzip, hashlib, json, os, platform, sqlite3, subprocess, sys, time
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "evidence" / "replay"
BASE = "edd7cb45c590c772503660c31868caca9dd77a6e"


RUN_COMMIT = "974c68013e44e1b7802a36148b27d2cc87aaee78"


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
        HERE / "modules.txt",
        HERE / "shards.csv",
        HERE / "additions.csv",
        HERE.parent / "replay_gates.csv",
        HERE.parent / "replay_gates.py",
    ]
    return dict(
        base=BASE,
        plans=commit(HERE),
        python=platform.python_version(),
        versions=deps,
        readers={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    )


def shards():
    with (HERE / "shards.csv").open() as f:
        return list(csv.DictReader(f))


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
        import resource, math

        now = time.process_time()
        if not finish and (OUT / "STOP").exists():
            raise RuntimeError("review hold")
        if not finish and self.limit - now > 90:
            return
        self.db.execute("begin immediate")
        left = (
            160 * 3600
            - (self.db.execute("select sum(n) from cpu").fetchone()[0] or 0)
            + self.limit
        )
        n = now if finish else min(math.floor(left), math.ceil(now) + 300)
        if not finish and (n - now < 90 or (OUT / "STOP").exists()):
            self.db.rollback()
            raise RuntimeError("STOP budget or review hold")
        self.db.execute("insert into cpu values(?)", (n - self.limit,))
        self.db.commit()
        self.limit = n
        if not finish:
            resource.setrlimit(resource.RLIMIT_CPU, (n - 1, resource.RLIM_INFINITY))


def run_stamp(current):
    """Reconstruct precisely the old stamp, including the old reader inventory."""
    frozen = json.loads((HERE / "run-readers.json").read_text())
    assert frozen["plans"] == RUN_COMMIT
    for filename, expected in frozen["readers"].items():
        if filename not in ("replay.py", "reduce_gates.py", "checks.py"):
            assert current["readers"][filename] == expected, filename
    return dict(current, **frozen)


def verify_keys(s, path, done):
    import streams
    import worker

    expected = {}
    for i, phase, key, seed, _, rows in streams.binding(
        s["study"], int(s["start"]), int(s["end"])
    ):
        cells = tuple(sorted({(r["family"], r["cell"]) for r in rows}))
        token = (phase, i, cells)
        assert token not in expected
        expected[token] = json.loads(
            json.dumps([worker.stable(key), seed], default=worker.convert)
        )
    assert len(expected) == done["keys"]
    pairs = 0
    with gzip.open(path, "rt", encoding="utf8") as f:
        for line in f:
            d = json.loads(line)
            token = d["primary"], d["index"], tuple(map(tuple, d["cells"]))
            assert d["study"] == s["study"] and token in expected
            assert expected.pop(token) == [d["key"], d["seed"]], token
            assert not d.get("stop") and d["pair"] == ("off" in d)
            pairs += d["pair"]
    assert not expected and pairs == done["pairs"]


def check(s, st):
    path = OUT / name(s)
    done = json.loads(path.with_suffix(".json").read_text())
    assert (
        done["stamp"] == run_stamp(st)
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
        n = worker.run(
            s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
        )
        assert n == int(s["keys"])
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
                dict(
                    stamp=st,
                    keys=n,
                    pairs=pairs,
                    sha256=digest(path.with_suffix(".jsonl.gz")),
                ),
                indent=2,
            )
            + "\n"
        )
        temp.replace(path.with_suffix(".json"))
        check(s, st)


def seal(jobs):
    return dict(
        runs=RUN_COMMIT,
        queue=digest(OUT / "queue.json"),
        reduction=stamp(),
        worst=digest(HERE.parent / "evidence-review/sampled-gates/worst.py"),
        assessment=digest(OUT / "assessment.jsonl"),
        shards={name(s): digest((OUT / name(s)).with_suffix(".json")) for s in jobs},
    )


def main():
    action, *args = sys.argv[1:]
    if action == "extend":
        if args:
            raise SystemExit("extend takes no arguments")
        import extend

        extend.command(sys.modules[__name__])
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
    if action in ("check", "reduce"):
        st = stamp()
        for s in jobs:
            check(s, st)
        if action == "reduce":
            assert not args
            import reduce_gates

            assert not (OUT / "STOP").exists()
            reduce_gates.reduce(jobs, OUT)
            import extend

            items = extend.load_items(OUT)
            queue = extend.plan(items, jobs, OUT)
            temp = OUT / "queue.partial"
            temp.write_text(json.dumps(queue), encoding="utf8")
            temp.replace(OUT / "queue.json")
            temp = OUT / "reduction.partial"
            temp.write_text(json.dumps(seal(jobs)))
            temp.replace(OUT / "reduction.json")
        return
    (s,) = jobs
    OUT.mkdir(parents=True, exist_ok=True)
    if action == "run":
        for stage in ("screen", "pair"):
            subprocess.run([sys.executable, __file__, stage, *args], check=True)
        return
    assert action in ("screen", "pair")
    budget = Budget()
    try:
        execute(s, action == "screen", budget)
    except Exception as exc:
        if not (OUT / "STOP").exists():
            (OUT / "STOP").write_text(name(s) + " " + str(exc) + "\n")
        raise
    finally:
        budget.tick(True)


if __name__ == "__main__":
    main()
