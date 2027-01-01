"""Windows process death during a gzip write, then resume and corruptions."""

import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).parent


def example():
    return Plan(
        "restart",
        BASE,
        "v1",
        ("a",),
        tuple(Task("set", i, 1, ("cell",), i, i + 1) for i in range(4)),
        "split",
    )


def fit(t, _):
    if t.replicate == 2:
        raise FloatingPointError("singular")
    return t.replicate


def refuse(fn, message):
    try:
        fn()
    except ValueError as e:
        assert message in str(e), str(e)
    else:
        raise AssertionError(message)


def verify(root):
    p = example()
    live = root / "live"
    assert len(list(live.rglob("*.tmp"))) == 1
    assert len(list(live.rglob("*.pkl.gz"))) == 1
    assert not (live / "done").exists()
    print("kill left 1 final, 1 temp, 0 receipts")
    refuse(lambda: merge(p, [live]), "Incomplete")
    snapshot(p, 1, live, root / "partial")
    restore(p, 1, root / "partial", root / "copy", "a")
    refuse(lambda: restore(p, 1, root / "partial", live, "a"), "absent")
    assert run(p, 1, root / "copy", fit, machine="a") == 1
    assert run(p, 1, live, fit, machine="a") == 1
    assert run(p, 1, root / "clean", fit, machine="a") == 0
    result = merge(p, [live])
    assert result == merge(p, [root / "clean"]) == merge(p, [root / "copy"])
    assert result[2][1][1]["class"] == "fitting_failure"
    print("resume, restored copy, clean identical; 1 recorded failure")
    assert run(p, 1, root / "time", fit, machine="a", seconds=0) == "paused"
    assert not (root / "time" / "done").exists()
    for other in [
        replace(p, run="y"),
        replace(p, commit="other"),
        replace(p, declaration="other"),
        replace(p, rule="shown_upper"),
    ]:
        refuse(
            lambda other=other: run(other, 1, live, fit, machine="a"),
            "foreign identity",
        )
    refuse(lambda: run(p, 1, live, fit, machine="b"), "machine")
    refuse(lambda: merge(p, []), "missing [1]")
    refuse(lambda: merge(p, [live, live]), "repeated [1]")
    (root / "alien").mkdir()
    write(root / "alien" / "identity", {"index": 2})
    refuse(lambda: merge(p, [live, root / "alien"]), "foreign [2]")
    q = replace(p, run="alien")
    run(q, 1, root / "other", fit, machine="a")
    path = p.checkpoints()[0]
    (live / path).write_bytes((root / "other" / path).read_bytes())
    refuse(lambda: merge(p, [live]), "Incomplete")
    refuse(lambda: read_one(p, live, p.tasks[0]), "Invalid checkpoint")
    paused = root / "time"
    other_file = p.checkpoints()[-1]
    (paused / other_file).write_bytes((root / "other" / other_file).read_bytes())
    refuse(lambda: run(p, 1, paused, fit, machine="a"), "Invalid checkpoint")
    assert not (paused / path).exists()
    t = p.tasks[0]
    frame = pd.DataFrame(
        {"cell": ["cell"], "replicate": [0], "covered": [1], "withheld": [0]}
    )
    for x in [float("nan"), float("inf"), -1, 2, "0", None]:
        refuse(
            lambda x=x: read(t, frame.assign(covered=x), [], p.rule), "Invalid coverage"
        )
    refuse(
        lambda: read(t, frame.drop(columns="covered"), [], p.rule), "Invalid coverage"
    )
    refuse(lambda: read(t, frame, [], None), "Missing withheld")
    refuse(lambda: read(t, frame, [("cell", 0)], p.rule), "repeated")
    refuse(lambda: read(t, frame.assign(cell="unknown"), [], p.rule), "foreign")
    refuse(lambda: read(t, frame.iloc[:0], [], p.rule), "missing")
    assert legs(1000, 10, 915, "split") == ((915, 1000), (915, 990))
    assert legs(1000, 10, 910, "worst_upper") == (None, (920, 1000))
    refuse(lambda: legs(3, 3, 0, "shown_upper"), "no shown")
    print("deadline, identity, membership, invalid hits and withheld controls passed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with TemporaryDirectory(dir=HERE) as tmp:
            killed = subprocess.run([sys.executable, __file__, tmp], check=False)
            print(os.name, "killed exit", killed.returncode, flush=True)
            assert killed.returncode != 0
            import pandas as pd
            from reading import legs, read
            from shards import (
                BASE,
                Plan,
                Task,
                merge,
                read_one,
                restore,
                run,
                snapshot,
                write,
            )

            verify(Path(tmp))
    else:
        from shards import BASE, Plan, Task, run

        run(example(), 1, Path(sys.argv[1]) / "live", fit, machine="a", kill=1)
