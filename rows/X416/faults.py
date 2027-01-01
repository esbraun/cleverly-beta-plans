"""Run from the parent of tmle and plans. No draws."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import cleverly

assert Path(cleverly.__file__).resolve().parent == Path("tmle/src/cleverly").resolve()
from tests.canonical import sharded_run as driver
from tests.studies import mediation_incremental_pilot as pilot
from tests.studies.evidence import properties
from tests.studies.evidence import replication as core


def run(root):
    for value in (float("nan"), float("inf"), 0):
        summary = properties.cell_summary([0], [0], [1], [value], [0], n=10, alpha=0.05)
        print("coverage", value, summary.covered.tolist())
    key = {"git": {"head": "here"}}
    shards = []
    for i in (1, 2, 3):
        folder = root / str(i)
        (folder / driver.SHARD_CHECKPOINTS).mkdir(parents=True)
        (folder / driver.SHARD_CHECKPOINTS / str(i)).write_bytes(b"unrelated")
        driver._write_json(
            folder / driver.SHARD_FILE,
            {
                "index": i,
                "total": 2,
                "shard": str(i),
                "key": driver.driver.digest(key),
                "head": "here",
                "declared": True,
                "complete": True,
                "run_key": key,
            },
        )
        shards.append(folder)
        # Each log is one pilot shard. Third has an undeclared cell.
        line = json.dumps({"mode": "test", "law": "x", "cell": str(i), "replicate": 0})
        (folder / "log.jsonl").write_text(line + "\n")
    harness = SimpleNamespace(
        checkpoint_files=lambda n, s: (
            [Path(str(s[0]))]
            if s and s[0] <= 2
            else ([] if s else [Path("1"), Path("2")])
        )
    )
    a, b, c = shards
    for name, parts in [("drop", [a]), ("repeat", [a, b, a]), ("foreign", [a, b, c])]:
        refused = driver.ShardedRun.merge_refusals(
            harness, parts, key, 2, declared=True
        )
        print(
            name,
            "pilot accepted",
            sorted(k[2] for k in pilot.read_raw(parts)),
            "driver",
            refused,
        )
    stamp = driver._shard_record(b)
    stamp.update(head="elsewhere", key="different")
    driver._write_json(b / driver.SHARD_FILE, stamp)
    reasons = driver.ShardedRun.merge_refusals(harness, [a, b], key, 2, declared=True)
    print("wrong commit/key", reasons)
    assert len(reasons) == 2
    with (b / "log.jsonl").open("a") as f:
        f.write('{"mode":')
    print("interrupted append ignored", len(pilot.read_raw([a, b])))
    task = core._Task("x", 0, 0, "g", None, core._ident("impl", "loop", "g", 0))

    def work(value):
        plan = core._Plan(lambda *_: value, None, None, None, "loop", "impl", root)
        return core._work(plan, task)[0]

    with patch.object(core.os, "replace", side_effect=InterruptedError):
        try:
            work("old")
        except InterruptedError:
            print("interrupted core finals", len(list(root.glob("*.pkl.gz"))))
    assert work("old") == "old"
    print("foreign checkpoint requested new, got", work("new"))

    def fit(k, _):
        if k == 1:
            raise FloatingPointError("singular")
        return k

    opts = {
        "n_jobs": 1,
        "label": "loop",
        "implementation": "impl",
        "cell_of": lambda k: "g",
        "replicate_of": int,
        "checkpoint": None,
    }
    out = core.fit_replicates([0, 1, 2], fit, **opts)
    print("failed fit", out.failed, out.failures["class"].tolist())
    try:
        core.fit_replicates([1], fit, **opts)
    except RuntimeError as exc:
        print("all failed", exc)


if __name__ == "__main__":
    with TemporaryDirectory(dir=Path(__file__).parent) as folder:
        run(Path(folder))
