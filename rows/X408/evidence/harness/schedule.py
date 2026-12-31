"""Draw schedules. Final mode requires the reviewed plan and both clean library revisions."""

import hashlib
import json
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROW = HERE.parents[1]
PLANS = ROW.parents[1]
ROOT = PLANS.parent
METHODS = {"iterated_mean": 200, "hazard": 30}
RUNS = ("main1", "main2", "build")
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
SIZES = (100, 600, 2000)
DEV = 408999


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


@cache
def review():
    import importlib.metadata

    for line in (HERE / "dependencies.txt").read_text().splitlines():
        package, version = line.split("==")
        assert importlib.metadata.version(package) == version, (package, version)
    plan = (ROW / "plan.md").read_text(encoding="utf8")
    if "Harness commit pending" in plan:
        raise RuntimeError("Unreviewed harness. Final draw prohibited.")
    hashes = [os.environ[k] for k in ("HARNESS_COMMIT", "TABLE_COMMIT", "BUILD_COMMIT")]
    for rev in hashes:
        assert re.fullmatch("[a-f0-9]{40}", rev) and rev in plan
    for root, rev in zip((PLANS, ROOT / "base", ROOT / "tmle"), hashes, strict=True):
        assert not git(root, "status", "--porcelain", "--untracked-files=all")
        if root == PLANS:
            assert not git(
                root, "diff", "--name-only", rev, "HEAD", "--", "rows/X408/evidence"
            )
            assert git(root, "merge-base", rev, "HEAD") == rev
        else:
            assert git(root, "rev-parse", "HEAD") == rev
    assert git(ROOT / "tmle", "merge-base", *hashes[1:]) == hashes[1]
    return hashes


def settings(mode):
    if not __debug__:
        raise RuntimeError("Assertions required")
    if mode == "dev":
        return None
    if mode != "final":
        raise ValueError(mode)
    return review()


def index_list(method, mode):
    if mode == "dev":
        return (
            [0, 1, 2, 3, 4, 5, 12, 39, 50, 57, 64, 197, 222]
            if method == "iterated_mean"
            else [0, 1, 2, 3, 4, 5, 12, 57, 64]
        )
    settings(mode)
    return range(METHODS[method])


def b_seed(mode, part, i):
    if mode == "dev":
        return [DEV + part, i]
    settings(mode)
    return [408270310 + part, i]


def a_seed(mode, n, h, r, m):
    if mode != "dev":
        settings(mode)
    return [408993 if mode == "dev" else 40827031, n, int(10 * h), int(10 * r), m]


def dump(obj):
    return json.dumps(obj, allow_nan=False, separators=(",", ":"))


def digest(obj):
    return hashlib.sha256(dump(obj).encode()).hexdigest()


def write(path, obj):
    with path.open("x", encoding="utf8", newline="\n") as fh:
        fh.write(dump(obj) + "\n")


def check_env():
    assert sys.version_info[:2] == (3, 13) and sys.dont_write_bytecode
    assert os.environ["PYTHONHASHSEED"] == "88001"
    assert all(os.environ[k] == "1" for k in THREADS)
    assert os.environ["OPENBLAS_CORETYPE"]
    if not __debug__:
        raise RuntimeError("Assertions required")
