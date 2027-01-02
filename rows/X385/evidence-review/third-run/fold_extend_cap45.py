"""Find every flagged draw in open streams of learned-rule-fold-covariance.

The third run stopped this study in its pair stage, so `extend` of the driver has no queue for
it. This script fits the same registered keys and seeds with the driver's own `extend.fit`, the
rule off and its probes on. One thing differs: a draw that the rule flags on the estimate that
an older check hides as well is a flagged draw here, not a stop (see README.md).

Use, with R set to the driver's folder and the usual PYTHONPATH and thread limits:
  python fold_extend.py SCREEN.sqlite OUT.sqlite check PROCESSES   flags of the screen again
  python fold_extend.py SCREEN.sqlite OUT.sqlite run PROCESSES     the streams in order
  python fold_extend.py SCREEN.sqlite OUT.sqlite count             what is saved
A stopped run continues where it was. CAP limits the CPU-hours of all `run` calls together.
"""

import json
import os
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

R = Path(os.environ["R"])
sys.path[:0] = [str(R), str(R.parent / "evidence-review/sampled-gates")]

import extend
import worker

SLUG = "learned-rule-fold-covariance"
CAP = 45 * 3600
# The streams where the screen flagged 1% or more, or whose gate has 2,000 draws.
# Cheapest first, then the largest one.
ORDER = [
    "ey_learned_rule[learned rule]",
    "stacked__value",
    "clusters_200__value",
    "strata__value",
    "levels__value_z0",
    "no_effect_500_rows__value",
    "five_splits__value",
    "constant_effect__value",
]


def fit(key, loop):
    try:
        return extend.fit(SLUG, key, loop)
    except RuntimeError as exc:
        if "X385 hit on earlier refusal" not in str(exc):
            raise
        return {"flag": True, "both": str(exc).rsplit(" ", 1)[-1]}


def connect(path):
    db = sqlite3.connect(path, timeout=120)
    db.execute(
        "create table if not exists flags(cell text,i integer,data text,primary key(cell,i))"
    )
    db.execute("create table if not exists cpu(n real)")
    return closing(db)


def targets():
    import streams

    out = {}
    for r in streams.gates():
        if r["study"] == SLUG and r["cell"] in ORDER and r["gate"] != "report":
            phase = r["gate"] == "performance"
            out[phase, r["family"], r["cell"]] = r["cell"]
    # One key writes the same draw for several families.
    seen = {}
    for q, cell in out.items():
        seen.setdefault(cell, q)
    return {q: cell for cell, q in seen.items()}


def check(screen, w, size):
    extend.observe_only()
    import streams  # Only after the rule is installed.

    with closing(sqlite3.connect(screen)) as db:
        want = {i: json.loads(d) for i, d in db.execute("select id,data from draws")}
    wrong = done = 0
    flagged = {i for i, d in want.items() if d["flag"]}
    for n, (i, phase, key, seed, loop, rows) in enumerate(
        streams.binding(SLUG, 0, 400)
    ):
        name = json.dumps(
            [SLUG, phase, i, sorted({(r["family"], r["cell"]) for r in rows})]
        )
        d = want[name]
        # Every flagged draw, every draw that only the older check hides, and a spread of others.
        if n % size != w or not (
            name in flagged or d["on"].get("earlier") or i % 25 == 7
        ):
            continue
        got = fit(key, loop)
        done += 1
        if got["flag"] != d["flag"] or d["seed"] != seed:
            wrong += 1
            print("DIFFERENT", name, got, flush=True)
    print("checked", done, "different", wrong, flush=True)
    return wrong


def run(out, w, size):
    extend.observe_only()
    lookup = targets()
    last = time.process_time()
    with connect(out) as db:
        for cell in ORDER:
            one = {q: c for q, c in lookup.items() if c == cell}
            assert len(one) == 1, cell
            for n, (_, i, key, seed, loop) in enumerate(extend.registered(SLUG, one)):
                if (
                    n % size != w
                    or db.execute(
                        "select 1 from flags where cell=? and i=?", (cell, i)
                    ).fetchone()
                ):
                    continue
                if (db.execute("select sum(n) from cpu").fetchone()[0] or 0) > CAP:
                    print("CAP", cell, i, flush=True)
                    return 0
                data = dict(key=worker.stable(key), seed=seed, **fit(key, loop))
                now = time.process_time()
                db.execute(
                    "insert into flags values(?,?,?)",
                    (cell, i, json.dumps(data, default=worker.convert)),
                )
                db.execute("insert into cpu values(?)", (now - last,))
                db.commit()
                last = now
            print(w, "end of", cell, flush=True)
    return 0


def main():
    screen, out, action, *rest = sys.argv[1:]
    if action == "count":
        with connect(out) as db:
            for row in db.execute(
                "select cell,count(*),sum(json_extract(data,'$.flag')) from flags group by cell"
            ):
                print(*row)
            print(
                "CPU-hours",
                (db.execute("select sum(n) from cpu").fetchone()[0] or 0) / 3600,
            )
        return 0
    size = int(rest[0])
    if len(rest) == 2:
        w = int(rest[1])
        return check(screen, w, size) if action == "check" else run(out, w, size)
    import subprocess

    parts = [subprocess.Popen([sys.executable, *sys.argv, str(w)]) for w in range(size)]
    codes = [p.wait() for p in parts]
    print("codes", codes)
    return any(codes)


if __name__ == "__main__":
    raise SystemExit(main())
