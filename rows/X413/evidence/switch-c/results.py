"""Assemble the successful callback runs and retain diagnostics separately."""

import re
from pathlib import Path

dest = Path(__file__).parent
runs = {}
for log in ("fit", "retry", "updated", "detail", "revision-live"):
    data = Path(log + ".log").read_text()
    for name, body in re.findall(
        r"^START (\S+)\n(.*?)^END \1 [0-9.]+$", data, re.DOTALL | re.MULTILINE
    ):
        if "PASS " + name in body:
            runs[name] = body
assert len(runs) == 22
(dest / "live.txt").write_text("".join(runs[k] for k in sorted(runs)))
base = Path("witness.log").read_text().splitlines()
(dest / "witness.txt").write_text("\n".join(base) + "\n")
with (dest / "checks.txt").open("w") as out:
    for name in (
        "static",
        "reader",
        "finalreader",
        "basechecks",
        "index",
        "indexbase",
        "slow",
        "slowbase",
        "lint",
        "format",
        "mypy",
        "docs",
        "rev-reader",
        "rev-links",
        "rev-docs",
    ):
        lines = Path(name + ".log").read_text().splitlines()
        print(name, lines[-1], file=out)
        for line in lines:
            if line.startswith("FAILED ") or (
                name == "slow" and line.startswith("E   AssertionError:")
            ):
                print(line, file=out)
