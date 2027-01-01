"""Independent review of X416 plan rev 1: the reviewer's own inputs, seeded, under two minutes.

Run from a folder that holds `tmle` and `plans` (as probes/check.py), with PYTHONPATH=tmle/src:tmle.
"""

import sys
import time
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "probes"))
from reading import legs, read
from shards import Plan, Task, merge, restore, run, snapshot

from tests.studies.evidence import replication as core
from tests.studies.evidence.properties import clopper_pearson


def said(fn):
    try:
        return f"accepted {fn()!r}"
    except Exception as error:
        return f"{type(error).__name__}: {str(error)[:110]}"


def fit(t, _):
    if t.cell == "lost":
        raise FloatingPointError("singular")
    return t.replicate


def nap(key, _):
    time.sleep(key[1])
    return key[0]


def host_loss(root):
    """A shard's host disappears after a good snapshot (a Spot VM, a reclaimed container)."""
    tasks = tuple(Task("set", i, 1 + i // 2, ("c",), i, i + 1) for i in range(4))
    plan = Plan("r", "c", "d", ("vm1", "vm2"), tasks, "split")
    for i in (1, 2):
        run(plan, i, root / str(i), fit, machine=f"vm{i}")
    snapshot(plan, 2, root / "2", root / "snap")
    print("M1 restore shard 2 on vm3:", said(lambda: restore(plan, 2, root / "snap", root / "r", "vm3")))
    moved = replace(plan, machines=("vm1", "vm3"))
    print("M1 plan that names vm3, same snapshot:", said(lambda: restore(moved, 2, root / "snap", root / "r", "vm3")))
    print("M1 plan that names vm3, finished shard 1:", said(lambda: merge(moved, [root / "1", root / "2"])))
    slots = replace(plan, machines=("slot1", "slot2"))
    for i in (1, 2):
        run(slots, i, root / f"s{i}", fit, machine=f"slot{i}")
    snapshot(slots, 2, root / "s2", root / "ssnap")
    restore(slots, 2, root / "ssnap", root / "sr", "slot2")
    print("M1 fix, the plan names slots: merged", len(merge(slots, [root / "s1", root / "sr"])), "of 4")


def availability():
    """Plan section 2: completions use N+k, W, H+j. A lost fit can also be a withheld one."""
    n, w, k, limit = 980, 20, 20, 0.02
    print(f"B1 withheld share, limit {limit}: kept fits {w / n:.4f}, plan's completion "
          f"{w / (n + k):.4f}, lost fits withheld {(w + k) / (n + k):.4f}")


def size_gate():
    """A size gate (rejection rate at most a ceiling) with withheld tests stored as no rejection."""
    n, w, hits, ceiling = 2000, 600, 126, 0.08
    a = clopper_pearson(hits, n, confidence_level=0.99).high
    b = clopper_pearson(hits, n - w, confidence_level=0.99).high
    print(f"M2 rejections {hits}, shown {n - w} of {n}: upper on all {a:.4f} (passes {a <= ceiling}), "
          f"upper on shown {b:.4f} (passes {b <= ceiling})")


def lonely_loss(root):
    """One recordable loss that is the only key its label has in the shard."""
    args = dict(n_jobs=1, label="x", implementation="i", cell_of=lambda t: t.cell,
                replicate_of=lambda t: t.replicate, checkpoint=None)
    good = [Task("ok", i, 1, ("c",), i, i + 1) for i in range(3)]
    bad = Task("lost", 0, 2, ("d",), 0, 1)
    print("M3 unsplit: failed positions", core.fit_replicates([*good, bad], fit, **args).failed)
    print("M3 shard 2 alone:", said(lambda: core.fit_replicates([bad], fit, **args)))


def waves(n, jobs, seconds):
    """One pool call, the plan's waves of `jobs`, and a pool call whose task source stops."""
    from joblib import Parallel, delayed

    def plan_waves(keys):
        out = []
        for i in range(0, len(keys), jobs):
            out += Parallel(n_jobs=jobs, return_as="generator")(delayed(nap)(k, None) for k in keys[i:i + jobs])
        return out

    def source(keys, deadline):
        for k in keys:
            if time.monotonic() >= deadline:
                return
            yield delayed(nap)(k, None)

    def stopping(keys, deadline=np.inf):
        return list(Parallel(n_jobs=jobs, return_as="generator")(source(keys, deadline)))

    keys = [(i, float(s)) for i, s in enumerate(seconds[:n])]
    stopping(keys[:jobs])
    times = []
    for f in (stopping, plan_waves):
        t = time.perf_counter()
        assert f(keys) == list(range(n))
        times.append(time.perf_counter() - t)
    part = stopping(keys, time.monotonic() + times[0] / 2)
    assert part == list(range(len(part)))
    print(f"M5 {n} fits, mean {np.mean(seconds[:n]) * 1e3:.1f} ms, {jobs} jobs: one call {times[0]:.2f} s, "
          f"waves {times[1]:.2f} s; stopped at half time: a clean prefix of {len(part)}")


def rows():
    """Five odd tables for the prototype reader."""
    t = Task("s", 0, 1, ("c",), 0, 2)
    base = pd.DataFrame({"cell": ["c", "c"], "replicate": [0, 1], "covered": [1, 0], "withheld": [0, 1]})
    for name, frame in {
        "boolean hits": base.assign(covered=[True, False]),
        "hit 1-1e-16 and 1-1e-12": base.assign(covered=[1 - 1e-12, 0.0]),
        "text withheld": base.assign(withheld=["0", "1"]),
        "pandas NA hit": base.assign(covered=pd.array([1, pd.NA], dtype="Int64")),
        "would-be hit kept on a withheld row": base.assign(covered=[1, 1]),
        "one value, all hits": base.assign(covered=1, withheld=0),
    }.items():
        print("rows", name, "->", said(lambda frame=frame: read(t, frame, [], "split")))
    print("rows one shown, a miss, of 1000, raw ceiling:", legs(1000, 999, 0, "shown_upper"))


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        host_loss(Path(folder))
        availability()
        size_gate()
        lonely_loss(Path(folder))
        rng = np.random.default_rng(416)
        waves(1500, 4, np.full(1500, 0.0005))
        waves(160, 4, rng.lognormal(np.log(0.08), 1.0, 160))
        rows()
