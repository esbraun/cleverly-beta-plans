"""Compare Sphinx warnings after removing the roots of both checkouts and ANSI colors."""

import re
import sys
from collections import Counter
from pathlib import Path


def messages(file, checkout):
    result = Counter()
    for line in Path(file).read_text().splitlines():
        if "WARNING:" in line:
            plain = re.sub(r"\x1b\[[0-9;]+m", "", line)
            plain = plain.replace(str(Path(sys.prefix).resolve()) + "/", "environment/")
            result[plain.replace(str(Path(checkout).resolve()) + "/", "")] += 1
    return result


base = messages(*sys.argv[1:3])
build = messages(*sys.argv[3:5])
print(
    "base",
    base.total(),
    "build",
    build.total(),
    "added",
    (build - base).total(),
    "removed",
    (base - build).total(),
)
assert base == build
for message, count in sorted(Counter(s.split("WARNING: ")[1] for s in build.elements()).items()):
    print(count, message)
