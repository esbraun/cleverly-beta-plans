"""Run as a script with a fresh scratch directory, BASE first on PYTHONPATH."""

import ast
import gzip
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import replay

SHARD = {
    "study": "canonical-stratified-incremental-msm",
    "start": "0",
    "end": "1",
    "keys": "3",
}


def original(path):
    return subprocess.check_output(
        ["git", "-C", replay.HERE, "show", replay.RUN_COMMIT + ":rows/X385/" + path]
    )


def snapshot(tmp):
    old = tmp / "replay"
    old.mkdir()
    readers = json.loads((replay.HERE / "run-readers.json").read_text())["readers"]
    for name in [*readers, "requirements.txt"]:
        file = (tmp if name.startswith("replay_gates.") else old) / name
        file.write_bytes(original(file.relative_to(tmp).as_posix()))
        if name not in ("checks.py", "reduce_gates.py", "replay.py"):
            assert (
                file.read_bytes()
                == (replay.HERE.parent / file.relative_to(tmp)).read_bytes()
            )

    def parts(file):
        data = file.read_bytes()
        lines = data.splitlines(True)
        return {
            getattr(n, "name", "dispatch"): b"".join(lines[n.lineno - 1 : n.end_lineno])
            for n in ast.walk(ast.parse(data))
            if (
                isinstance(n, (ast.FunctionDef, ast.ClassDef))
                and n.name in ("execute", "Budget", "stamp", "run")
            )
            or (isinstance(n, ast.If) and ast.unparse(n.test) == "action == 'run'")
        }

    for name in ("replay.py", "worker.py"):
        assert parts(old / name) == parts(replay.HERE / name)
        print(name, sorted(parts(old / name)), "identical")
    return old


def make(tmp, on):
    # The byte snapshot has no .git. Resolve only its HEAD from the object used above.
    sys.path.insert(0, str(tmp / "replay"))
    sys.modules.pop("replay")
    import replay as driver

    assert driver.HERE == tmp / "replay"
    commit = driver.commit
    driver.commit = lambda p: replay.RUN_COMMIT if p == driver.HERE else commit(p)
    driver.OUT = tmp
    if os.name == "nt":
        sys.modules["fcntl"] = SimpleNamespace(
            flock=lambda *_: None, LOCK_EX=1, LOCK_NB=2
        )
        sys.modules["resource"] = SimpleNamespace(
            setrlimit=lambda *_: None, RLIMIT_CPU=0, RLIM_INFINITY=-1
        )
    b = driver.Budget()
    try:
        driver.execute(SHARD, on, b)
    finally:
        b.tick(True)
    import cleverly

    print(
        Path(cleverly.__file__).resolve().parents[2].name,
        "CPU ledger",
        b.db.execute("select sum(n) from cpu").fetchone(),
    )


def verify(tmp):
    import cleverly

    print(Path(cleverly.__file__).resolve().parents[2].name)
    replay.OUT = tmp
    st = replay.stamp()
    path = tmp / replay.name(SHARD)
    meta = path.with_suffix(".json")
    data = path.with_suffix(".jsonl.gz")
    good = meta.read_bytes(), data.read_bytes()
    replay.check(SHARD, st)
    for mutation in ("plans", "numpy", "seed", "key"):
        done = json.loads(good[0])
        if mutation == "plans":
            done["stamp"]["plans"] = "0" * 40
        elif mutation == "numpy":
            done["stamp"]["versions"]["numpy"] = "0.0"
        else:
            drawn = [json.loads(line) for line in gzip.decompress(good[1]).splitlines()]
            d = next(x for x in drawn if x["primary"])
            d[mutation] = -1
            data.write_bytes(
                gzip.compress(b"".join(json.dumps(d).encode() + b"\n" for d in drawn))
            )
            done["sha256"] = replay.digest(data)
        meta.write_text(json.dumps(done))
        try:
            replay.check(SHARD, st)
        except AssertionError:
            print("refused", mutation)
        else:
            raise AssertionError("accepted " + mutation)
        finally:
            meta.write_bytes(good[0])
            data.write_bytes(good[1])
    replay.check(SHARD, st)


if __name__ == "__main__":
    tmp = Path(sys.argv[1]).resolve()
    if len(sys.argv) > 2:
        if sys.argv[2] == "verify":
            verify(tmp)
        else:
            make(tmp, sys.argv[2] == "screen")
    else:
        tmp.mkdir()
        snapshot(tmp)
        for stage in ("screen", "pair", "pair"):
            subprocess.run([sys.executable, __file__, tmp, stage], check=True)
        verify(tmp)
