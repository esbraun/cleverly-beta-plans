"""Compare two logs, allowing only a change to the final warning multiplicity."""

import sys, re
from pathlib import Path

a, b = (Path(p).read_text().splitlines() for p in sys.argv[1:])
assert a and len(a) == len(b)
for left, right in zip(a, b, strict=True):
    assert left == re.sub(r"\[[12]\]$", "[]", right), (left, right)
    assert "Traceback" not in left and "AssertionError" not in left
print(len(a), "rows identical except new warning counts")
