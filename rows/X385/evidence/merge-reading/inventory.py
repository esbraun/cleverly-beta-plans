"""Run from the merge with lazy fetching disabled."""

import os
import subprocess
from collections import Counter
from pathlib import Path

os.environ["GIT_NO_LAZY_FETCH"] = "1"
os.environ["GIT_OPTIONAL_LOCKS"] = "0"


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf8").splitlines()


merge, first, second = git("rev-list", "--parents", "-n", "1", "HEAD")[0].split()
assert merge.startswith("45ef1684")
base = git("merge-base", first, second)[0]
print("merge and parents", merge[:12], first[:12], second[:12], "base", base[:12])


def changes(parent):
    paths = git("diff", "--name-only", base, parent, "--", ".", ":!tests/canonical")
    paths += git(
        "diff",
        "--name-only",
        base,
        parent,
        "--",
        "tests/canonical/recorded-before.md",
        "tests/canonical/property_differential.py",
        "tests/canonical/asymmetric-audit-screen.csv",
        "tests/canonical/interval-audit-screen.csv",
        "tests/canonical/clause-bindings.csv",
    )
    return set(paths)


a, b = changes(first), changes(second)
print("common files", len(a & b))
for path in sorted(a & b):
    lines = Counter(Path(path).read_text(encoding="utf8").splitlines())

    def missing(parent, path=path, lines=lines):
        diff = git("diff", "-U0", base, parent, "--", path)
        added = Counter(
            s[1:] for s in diff if s.startswith("+") and not s.startswith("+++")
        )
        return [s.strip()[:96] for s in added if s.strip() and s not in lines]

    lost = [missing(p) for p in (first, second)]
    print(path, *(len(m) for m in lost))
    if path.endswith((".md", "tiers.py")):
        for m in lost:
            for s in m:
                print("  ", s)
for paths, parent in ((a - b, first), (b - a, second)):
    moved = [
        path
        for path in sorted(paths)
        if git("diff", "--name-only", parent, merge, "--", path)
    ]
    print("different from sole editing parent", moved)
for p in (first, second):
    print("test changes since", p[:12])
    print(*git("diff", "--name-only", p, merge, "--", "tests/unit"), sep="\n")
