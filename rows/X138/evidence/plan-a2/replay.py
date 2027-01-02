"""Deterministic replay of the development extract. No random draws."""

import json
from pathlib import Path
from collections import Counter
from statistics import median

q = Path(__file__).resolve().parents[2] / "probes"


def read(path):
    return list(map(json.loads, (q / path).read_text().splitlines()))


grid = read("p02c-records/grid.jsonl")
spent = read("attempt4-development-designs.jsonl")
single = [d for d in spent if "cpu_s" in d]


def factor(r):
    return max(r, 1 / r)


if __name__ == "__main__":
    print("grid, spent, single", len(grid), len(spent), len(single))
    for key in sorted(set((d["member"], d["task"]) for d in single)):
        rows = [d for d in single if (d["member"], d["task"]) == key]
        print(key, len(rows))
        for d in rows:
            p = d["attempt4_predicted_s"]
            if p is None:
                print("outside", d["design"])
                continue
            r = p / d["cpu_s"]
            assert abs(r - d["attempt4_ratio"]) < 1e-8
            if factor(r) > 1.5:
                print(
                    d["design"],
                    "pred adj raw ratios",
                    p,
                    d["cpu_s"],
                    d["cpu_s_raw"],
                    r,
                    p / d["cpu_s_raw"],
                )
