"""Run as a script with a fresh scratch directory, BASE first on PYTHONPATH."""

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


def make(tmp, on):
    driver = replay
    driver.OUT = tmp
    driver.cap = lambda: 3600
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
    for mutation in ("plans", "base", "numpy", "reader", "seed", "key"):
        done = json.loads(good[0])
        if mutation == "plans":
            done["stamp"]["plans"] = "974c68013e44e1b7802a36148b27d2cc87aaee78"
        elif mutation == "base":
            done["stamp"]["base"] = "0" * 40
        elif mutation == "reader":
            done["stamp"]["readers"]["worker.py"] = "0" * 64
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
        for stage in ("screen", "pair", "pair"):
            subprocess.run([sys.executable, __file__, tmp, stage], check=True)
        verify(tmp)
