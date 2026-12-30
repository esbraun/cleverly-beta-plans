"""Fit one 200-draw block of a flagged key with the study's own key_rows, into its own folder."""
import shutil, sys
from pathlib import Path
from tests.studies import few_cluster_point_estimands as study
side, law, count, start = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
real = side / f"{law}-{count}"; stem = f"chunk-{start:06d}"
if (real / f"{stem}.parquet").exists(): raise SystemExit
work = side.parent / f"work-{side.name}-{law}-{count}-{start}"; work.mkdir(exist_ok=True)
for s in range(0, start, 200):  # placeholders: key_rows starts at the first missing block
    for e in ("json", "parquet"): shutil.copy(real / f"chunk-000000.{e}", work / f"chunk-{s:06d}.{e}")
study.CONFIGURATIONS = {"drtmle_known": study.CONFIGURATIONS["drtmle_known"]}
study.key_rows((law, "projection_difference", count), stream="property", replicates=start + 200, checkpoint=work)
for e in ("json", "parquet"): shutil.move(work / f"{stem}.{e}", real / f"{stem}.{e}")
shutil.rmtree(work); print("block", side.name, start, flush=True)
