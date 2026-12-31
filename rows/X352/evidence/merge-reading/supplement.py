"""Condense the isolation runs and keep the exact case names."""
from pathlib import Path
import re

root = Path(__file__).resolve().parent


def log(batch):
    return (root / (batch + ".log")).read_text(encoding="utf8").splitlines()


for batch in ("comp02", "compmain04", "compx35204", "pilot02", "pilotmain03", "tilt02"):
    lines = log(batch)
    print(batch, lines[0])
    for line in lines:
        if line.startswith(("tests/unit/", "E   numpy.", "INTERNALERROR> MemoryError")):
            print(line.rstrip())

passed = set()
for batch in ("flags02", "flag03", "omission02", "skew02", "reach03"):
    lines = log(batch)
    assert lines[0] == "verified tmle"
    print(batch, lines[-1].strip("= "))
    for line in lines:
        if match := re.match(r"^(tests/unit/.*?::.+) PASSED ", line):
            passed.add(match[1])
print(len(passed), "distinct supplemental passes")
for test in sorted(passed):
    print(test)
