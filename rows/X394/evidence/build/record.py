"""Summarize runs without machine-specific paths, and compare failures and reports."""

from pathlib import Path
from hashlib import sha256
import re

here = Path(__file__).resolve().parent
logs = Path.cwd().parent / "scratch"


def output(s):
    return s.read_text(encoding="utf8").splitlines()


def failed(lines):
    return [s[7:] for s in lines if s.startswith("FAILED ")]


assert Path.cwd().name == "tmle"
base = output(here / "bits-base.txt")
now = output(here / "bits-tmle.txt")
assert base == now and base[-1] == "complete"
print("Matching reports", len(base) - 2, "estimates", sum(int(s.split()[-2]) for s in base[1:-1]))
print(
    "SHA256 of each LF-normalized report file",
    sha256(("\n".join(base) + "\n").encode()).hexdigest(),
)
cases = []
for tag in (
    "red-tmle",
    "first-tmle",
    "repair-tmle",
    "names-tmle",
    "static-tmle",
    "routes-tmle",
    "failures-base",
):
    rows = output(logs / (tag + ".log"))
    print(tag, rows[-1])
    errors = failed(rows)
    if tag in ("static-tmle", "routes-tmle"):
        cases.extend(errors)
    if tag == "failures-base":
        assert errors == cases and len(cases) == 16
    if tag != "failures-base":
        for node in errors:
            print(" ", node)
    for row in rows:
        if row.startswith("E   Max ") and tag in ("routes-tmle", "failures-base"):
            print(row)
print("Same 16 failures on BASE")
print(output(logs / "types.log")[-1])
print("Docs impact", output(logs / "impact2")[-1])
print("Sphinx", output(logs / "docs.log")[-1])
print("Prose", output(logs / "prose")[1])
print("Build positions of BASE anchors")
from difflib import SequenceMatcher

paths = {}
for row in output(here / "audit.txt"):
    path, index, *rest = row.split(" ")
    if path.startswith("src/"):
        continue
    paths.setdefault(path, []).append(int(index))
for path, anchors in paths.items():
    p = Path("src/cleverly") / (path + ".py")
    old = output(Path("../base") / p)
    new = output(p)
    if old == new:
        print(path, "unchanged", *anchors)
        continue
    blocks = SequenceMatcher(None, old, new, autojunk=False).get_opcodes()

    def report(i):
        for op, a, b, c, d in blocks:
            if a < i <= b and op == "delete":
                return "removed"
            if a < i <= b:
                return str(i + c - a) if op == "equal" else f"{op} {c + 1}-{d}"

    print(path, ", ".join(f"{i}->{report(i)}" for i in anchors))
