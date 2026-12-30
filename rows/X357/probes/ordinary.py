"""Independent control batches. Zero lower-bound argument selects the default."""

import runpy
import sys
from pathlib import Path

for j, (name, p, q, h, b) in enumerate(
    [
        ("balanced", 0.3, 0.2, 0.4, 0),
        ("modest", 0.02, 0.1, 0.1, 0),
        ("minor", 0.003, 0.01, 0.4, 0.001),
        ("moderate", 0.01, 0.05, 0.1, 0),
    ]
):
    sys.argv = [
        "repro.py",
        name,
        str(4000000 + j * 10000),
        "400",
        *map(str, (p, q, h, b)),
    ]
    runpy.run_path(str(Path(__file__).with_name("repro.py")), run_name="__main__")
