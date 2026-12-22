"""Compare two property outputs of few_cluster_point_estimands: every file byte for byte.

``key.csv`` holds each key's CPU time, so its ``cpu_seconds`` column alone may differ.
Usage: ``python resume_check.py UNINTERRUPTED RESUMED``. Exit code 1 on any other difference.
"""

import sys
from pathlib import Path

import pandas as pd


def files(root: Path) -> list[str]:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())


def main(a: Path, b: Path) -> int:
    names = files(a)
    bad = [] if names and names == files(b) else ["the file lists differ, or are empty"]
    for name in names:
        if not (b / name).exists() or (a / name).read_bytes() == (b / name).read_bytes():
            continue
        if Path(name).name == "key.csv":
            x, y = (pd.read_csv(root / name).drop(columns="cpu_seconds") for root in (a, b))
            if x.equals(y):
                continue
        bad.append(name)
    print("\n".join(bad) if bad else f"identical: {len(names)} files")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2])))
