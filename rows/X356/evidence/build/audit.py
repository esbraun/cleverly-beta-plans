"""Recheck the saved paired draws, with a maximum by study and by field."""

from collections import Counter
import json, math, sys
from pathlib import Path
import probe


def audit():
    with (
        (probe.scratch / "tmle-short.jsonl").open() as head,
        (probe.scratch / "base-short.jsonl").open() as base,
    ):
        peaks = {}
        status = Counter()
        for a, b in zip(base, head, strict=True):
            a, b = map(json.loads, (a, b))
            probe.compare(a, b)
            group = (
                "few_cluster_point_estimands" if "/" in a[0] else "projection_methods"
            )
            for name, (shown, label, interval, v) in a[4].items():
                status[group, shown] += 1
                for key, value in v.items():
                    scale = v.get("reported", v["plugin"]) or 1.0
                    d = abs(value - b[4][name][3][key]) / scale
                    assert math.isfinite(d) and d <= 1e-6
                    peaks[group, key] = max(d, peaks.get((group, key), 0))
    for k, v in sorted(status.items()):
        print(*k, v)
    for k, v in sorted(peaks.items()):
        print(*k, v)
    assert (
        Path("base/src/cleverly/estimators/drtmle.py").read_bytes()
        == Path("tmle/src/cleverly/estimators/drtmle.py").read_bytes()
    )
    changed = []
    for p in Path("base/src").rglob("*.py"):
        if p.read_bytes() != (Path("tmle") / p.relative_to("base")).read_bytes():
            changed.append(p.relative_to("base").as_posix())
    print("changed source", sorted(changed))


if __name__ == "__main__":
    audit()
