"""Fit the open streams of the first X385 run with several processes, before `extend` reads them.

It writes the same rows into the same extension.sqlite as `extend` of the pinned driver: the
registered keys and seeds, the driver's own `fit` with the rule off, and one commit a draw. The
ledger, its cap of 180 CPU-hours, the seal and the study stops are the driver's, with the cap of replay_room1_cap180.py. Afterwards run
`replay_room1_cap180.py extend`. It checks every saved key and seed, fits what is missing, and reads.

Use: python replay_extend1.py PROCESSES, next to replay_room1_cap180.py, with R set to the driver's folder.
"""

import fcntl
import json
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import replay_room1_cap180  # checks the driver's digest, sets its reservations and sys.path

import holds
import replay
import extend
import worker

OUT = replay.OUT


def connect():
    return closing(sqlite3.connect(OUT / "extension.sqlite", timeout=120))


def order():
    """Cheapest stream first, as in the driver."""
    tasks = json.loads((OUT / "queue.json").read_text(encoding="utf8"))
    return sorted(tasks.items(), key=lambda t: (t[1]["price_cpu_hours"], t[0]))


def part(w, size):
    budget = replay.Budget()
    extend.observe_only()
    done = 0
    try:
        with connect() as db:
            for token, task in order():
                slug = task["study"]
                lookup = {tuple(cell): token for cell in task["cells"]}
                for n, (_, i, key, seed, loop) in enumerate(extend.registered(slug, lookup)):
                    if n % size != w:
                        continue
                    if slug in holds.stopped(OUT):
                        break
                    if db.execute("select 1 from flags where stream=? and i=?", (token, i)).fetchone():
                        continue
                    budget.tick()
                    try:
                        data = dict(key=worker.stable(key), seed=seed, **extend.fit(key, loop))
                    except Exception as exc:  # noqa: BLE001 - record the study error
                        try:
                            holds.record(OUT, slug, "extend", f"{token} {i} {exc!r}")
                        except FileNotFoundError:
                            assert slug in holds.stopped(OUT)  # Another process was first.
                        break
                    db.execute(
                        "insert into flags values(?,?,?)",
                        (token, i, json.dumps(data, default=worker.convert)),
                    )
                    db.commit()
                    done += 1
                print(w, token[:120], "draws so far", done, flush=True)
    finally:
        budget.tick(True)


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "part":
        return part(int(sys.argv[2]), int(sys.argv[3]))
    size = int(sys.argv[1])
    with (OUT / "extension.lock").open("a") as lock, connect() as db:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # No `extend` may run beside this.
        if (OUT / "STOP").exists():
            raise SystemExit("review hold")
        stops = holds.stopped(OUT)
        jobs = [
            s
            for s in replay.shards()
            if stops.get(s["study"], {}).get("stage", "extend") in ("extend", "exact")
        ]
        seal = replay.seal(jobs)
        assert json.loads((OUT / "reduction.json").read_text()) == seal
        extend.checkpoint(db, seal)
        db.execute("create table if not exists finished(done integer)")
        db.commit()
        assert not db.execute("select 1 from finished").fetchone()
        me = str(Path(__file__).resolve())
        parts = [
            subprocess.Popen([sys.executable, me, "part", str(w), str(size)]) for w in range(size)
        ]
        codes = [p.wait() for p in parts]
        print("codes", codes, "saved", db.execute("select count(*) from flags").fetchone()[0])
    holds.report(OUT)
    raise SystemExit(any(codes))


if __name__ == "__main__":
    main()
