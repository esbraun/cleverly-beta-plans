import sys, warnings, time
from pathlib import Path

warnings.filterwarnings("ignore")
import cleverly

root = Path(__file__).resolve().parent
repo = root.parents[4] / "tmle"
assert Path(cleverly.__file__).resolve() == repo / "src/cleverly/__init__.py", (
    cleverly.__file__
)
import numpy as np
import pandas as pd


def run(file, stop, fn):
    path = root / (file + ".csv")
    start = 0
    if path.exists():
        raw = path.read_bytes()
        if not raw.endswith(b"\n"):
            raw = raw[: raw.rfind(b"\n") + 1]
            path.write_bytes(raw)
        start = len(raw.splitlines())
    with path.open("a", encoding="utf8", newline="\n") as out:
        for j in range(start, stop):
            vals = fn(j)
            print(j, *vals, sep=",", file=out, flush=True)
            if j in (0, 99) or j % 500 == 499:
                print(time.strftime("%H:%M:%S"), file, j, *vals, flush=True)
