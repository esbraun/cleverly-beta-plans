"""Account for paths and added lines from both parents. No study data."""

import os
from collections import Counter
from pathlib import Path
from subprocess import check_output


def git(*args):
    return check_output(
        ["git", "-C", "tmle", *args],
        text=True,
        encoding="utf-8",
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0"),
    ).splitlines()


base = git("merge-base", "HEAD^1", "HEAD^2")[0]
parents = ("HEAD^1", "HEAD^2")
scope = [
    "src",
    "docs",
    "tests/unit",
    "tests/studies",
    "tests/tiers.py",
    "tests/docs_map.py",
    "tests/canonical/recorded-before.md",
]


def changed(x, y):
    return set(git("diff", "--name-only", "--no-renames", x, y, "--", *scope))


left, right = [changed(base, p) for p in parents]
joined = changed("HEAD^1", "HEAD") & changed("HEAD^2", "HEAD")
print(
    "base",
    base,
    "both branches",
    len(left & right),
    "merge differs from both",
    len(joined),
)
print("merge-only changes to one-sided files", sorted(joined - (left & right)))
for path in sorted(left & right):
    lines = set(Path("tmle", path).read_text(encoding="utf-8").splitlines())
    delta = []
    for p in parents:
        plus = {
            line[1:]
            for line in git("diff", "-U0", base, p, "--", path)
            if line.startswith("+") and not line.startswith("+++")
        }
        delta.append(len(plus - lines))
    print(path, "distinct added lines absent", *delta)
for tree in ["x385", "main", "tmle"]:

    def read(path, tree=tree):
        return Path(tree, path).read_text(encoding="utf-8")

    ledger = read("tests/canonical/recorded-before.md")
    rows = [s for s in ledger.splitlines() if s.startswith("| `")]
    ids = Counter(s.split("`")[1] for s in rows)
    print(
        tree,
        "ledger",
        len(rows),
        "unique",
        len(ids),
        "X352",
        sum("X352" in s for s in rows),
        "X385",
        sum("X385" in s for s in rows),
    )
    for test in (
        "constant_level",
        "policy_ratio_interval",
        "policy_ratio_interval_design",
    ):
        name = f"tests/unit/test_{test}.py"
        if Path(tree, name).is_file():
            print(
                test,
                "test definitions",
                read(name).count("def test_"),
                "tier mentions",
                read("tests/tiers.py").count(f'"{test}"'),
            )
