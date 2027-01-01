"""Run from the directory containing the three checkouts."""

import os
import subprocess
import sys
from pathlib import Path

parents = ""
for tree in ("x396", "main", "tmle"):
    root = Path(tree).resolve()
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, (root / "src", root))))
    result = subprocess.run(
        [sys.executable, Path(__file__).resolve().with_name("compare.py")],
        cwd=root,
        env=env,
        input=parents,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    if tree == "tmle":
        print(result.stdout, end="")
    else:
        parents += result.stdout
