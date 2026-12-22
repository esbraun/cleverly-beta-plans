"""CPU-hours of the committed run that OUT and SCRATCH already cover: ``g_rate.py OUT SCRATCH``."""

import sys
from pathlib import Path

import pandas as pd

timing = pd.read_csv("tests/canonical/few_cluster_point_estimands/property-timing.csv")
hours = {
    f"{law}__{option}__j{int(clusters)}": seconds / 3600
    for law, option, clusters, seconds in zip(
        timing.law, timing.option, timing.clusters, timing.cpu_seconds, strict=True
    )
}
done = sum(hours[p.parent.name] for p in Path(sys.argv[1]).glob("*/done"))
blocks = Path(sys.argv[2]).glob("*.chunks/chunk-*.parquet")
done += sum(hours[p.parent.name.removesuffix(".chunks")] / 40 for p in blocks)
print("committed CPU-hours covered:", round(done, 2))
