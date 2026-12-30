"""Check the shared paths for additions lost in the merge. Run from the library."""

from pathlib import Path
from collections import Counter
import json
import subprocess

base = "ef521ad4"


def git(*args):
    return subprocess.check_output(["git", *args]).decode()


paths = [
    "--",
    "src",
    "docs",
    "tests/unit",
    "tests/studies",
    "tests/tiers.py",
    "tests/canonical/clause-bindings.csv",
    "tests/canonical/recorded-before.md",
]


def changed(r):
    return set(git("diff", "--name-only", base, r, *paths).splitlines())


for f in sorted(changed("HEAD") & changed("MERGE_HEAD")):
    data = [git("show", r + ":" + f) for r in (base, "HEAD", "MERGE_HEAD")] + [
        Path(f).read_text(encoding="utf8")
    ]
    assert "<<<<<<<" not in data[-1]
    if f.endswith("ipynb"):
        _, l, r, m = [json.loads(s)["cells"] for s in data]
        for i, (a, b, c) in enumerate(zip(l, r, m, strict=True)):
            assert c["source"] == (b if i in (41, 42) and "separable" in f else a)["source"], (f, i)
        print(f, "sources matched")
        continue
    b, l, r, m = [Counter(x.strip() for x in s.splitlines() if x.strip()) for s in data]
    miss = ((l | r) - b) - (m - b)
    extra = (m - b) - ((l - b) + (r - b))
    print(f, len(miss), len(extra))
    if miss:
        print(str(list(miss))[:240])
