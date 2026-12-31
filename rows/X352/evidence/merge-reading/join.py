"""Run from the merge. Restrict every historical read to text paths."""
from pathlib import Path
from collections import Counter
import subprocess
import os
import hashlib
import re

os.environ["GIT_NO_LAZY_FETCH"] = "1"


def git(*args):
    return subprocess.check_output(["git", *args]).decode("utf8").splitlines()


base = git("merge-base", "HEAD^1", "HEAD^2")[0]
print("parents", *git("show", "-s", "--format=%P", "HEAD"), "base", base)
ledger = "tests/canonical/recorded-before.md"
paths = ["src", "docs", "tests", ":!tests/canonical"]
sides = [set(git("diff", "--name-only", base, ref, "--", *paths)) for ref in ("HEAD^1", "HEAD^2")]
print("outside canonical", *(len(s) for s in sides), "shared", len(set.intersection(*sides)))
for path in sorted(set.intersection(*sides) | {ledger}):
    values = [git("show", f"{ref}:{path}") for ref in (base, "HEAD^1", "HEAD^2", "HEAD")]
    b, left, right, merged = map(Counter, values)
    residual = merged.copy()
    residual.update(b)
    residual.subtract(left)
    residual.subtract(right)
    delta = {k: v for k, v in residual.items() if v and k.strip()}
    print(path, "nonblank line count discrepancies", len(delta))
    for line, count in list(delta.items())[:8]:
        print(count, line.strip()[:105])
    if path == ledger:
        def rows(lines):
            return {line.split("`")[1]: line for line in lines if line.startswith("| `")}
        old, first, second, new = map(rows, values)
        print("ledger counts", *(len(x) for x in (old, first, second, new)))
        for parent in first, second:
            changed = {k for k in set(parent) | set(old) if old.get(k) != parent.get(k)}
            print("changed rows", len(changed), *sorted(changed))
            assert all(new.get(k) == parent.get(k) for k in changed)
        for name, row in new.items():
            if "X352" in row or row != first.get(name):
                data = Path("tests/canonical", name, "manifest.json").read_bytes()
                assert hashlib.sha256(data).hexdigest() in row, name
        print("X352 rows", sum("X352" in v for v in new.values()), "changed hashes checked")

for p in ("tests/studies/policy_ratio_interval.py", "tests/unit/test_policy_ratio_interval_design.py",
          "docs/technical-reference/policy-ratio-interval.md", "tests/canonical/policy_ratio_interval"):
    assert not git("diff", "--name-only", "HEAD^1", "HEAD", "--", p)
print("registration paths unchanged")
for tree in ("x352", "main", "tmle"):
    root = Path("..", tree, "docs/technical-reference/method-evidence")
    lines = (root / "validation-grid.md").read_text(encoding="utf8").splitlines()
    rows = [line for line in lines if line.startswith("| ")][2:]
    print(tree, "grid rows", len(rows), "MSM cumulative", sum("msm-cumulative-bound.md" in r for r in rows))
