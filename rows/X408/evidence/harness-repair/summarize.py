"""Check and summarize the full development shards after their comparisons."""

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

folder = Path(sys.argv[1])


def read(stem):
    return json.loads((folder / (stem + ".json")).read_text(encoding="utf8"))


nonce = (folder / "nonce").read_text().strip()
cells = [c for n in (100, 600, 2000) for c in read(f"A-{n}")["cells"]]
expected = list(product([408993], (100, 600, 2000), (2, 7), (5, 1), (1, 3)))
assert [tuple(c["seed"]) for c in cells] == expected
counts = Counter()
for cell in cells:
    assert cell["counts"]["accepted"] == 2000
    assert cell["comparisons"] == 12000 and cell["discrepancies"] == 0
    counts.update(cell["counts"])
summary = {"A": {"counts": counts, "comparisons": sum(c["comparisons"] for c in cells)}}
for method, size in (("iterated_mean", 200), ("hazard", 30)):
    counts = Counter()
    parts = []
    for part in (0, 1):
        stem = f"{method}-{part}"
        result = read(stem + "-comparison")
        assert result.pop("nonce") == nonce
        assert result["counts"]["full"] + result["counts"]["nonfull"] == size
        for role in ("main1", "main2", "build"):
            manifest = read(f"{stem}-{role}")
            assert manifest["mode"] == "dev" and manifest["rows"] == size
            assert manifest["nonce"] == nonce
        parts.append(result)
        counts.update(result["counts"])
    assert all(counts[k] > 0 for k in ("full", "nonfull", "changed", "retained"))
    summary[method] = {"counts": counts, "parts": parts}
print(json.dumps(summary, separators=(",", ":")))
