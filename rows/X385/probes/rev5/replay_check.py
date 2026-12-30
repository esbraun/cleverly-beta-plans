"""Run once per source tree with its src and root first on PYTHONPATH."""
from hashlib import sha256
from pathlib import Path
import sys

import cleverly
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from tests.studies import few_cluster_longitudinal_designs as study

root = Path(sys.argv[1]).resolve()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
assert Path(study.__file__).resolve().is_relative_to(root / "tests")
name, fit = "k2_l2_none_survival", "ltmle_in_sample_known"
design = study.law.DESIGNS_BY_NAME[name]
frames, rows = [], []
for i in range(20):
    seed = study.draw_seed(name, "equal40", 10, i, "property", study.S_L2.seed)
    frame = study.law.draw(design, 10, "equal40", seed, latent="scaled")
    frames.append(frame)
    batch, dropped = study.fit_rows(fit, design, "equal40", 10, i, frame, requested=400)
    assert not dropped
    rows.extend(batch)

keys = ["estimate_cell", "replicate"]
got = study.audit_rows(pd.DataFrame(rows), below=100).set_index(keys).sort_index()
folder = Path("tmle/tests/canonical/few_cluster_longitudinal_designs")
parts = []
for path in sorted(folder.glob("property-audit-rows.part-002.parquet")):
    for batch in pq.ParquetFile(path).iter_batches(8192, columns=keys + list(got), use_threads=False):
        df = batch.to_pandas(use_threads=False)
        cell = df.estimate_cell
        take = cell.str.startswith(f"{fit}-{name}-") & cell.str.endswith("__equal40__j10")
        if take.any():
            parts.append(df[take & (df.replicate < 20)].copy())
old = pd.concat(parts).set_index(keys).sort_index()
assert len(got) and got.index.is_unique and got.index.equals(old.index)
old.trigger = old.trigger.fillna("")
fields = ["estimate", "std_error", "iid_std_error"]
print(root.name, np.__version__, len(frames), got.shape)
for table in (pd.concat(frames), got[fields]):
    print(sha256(table.to_csv(float_format="%.17g", lineterminator="\n").encode()).hexdigest())


def compare(reference):
    assert got.index.equals(reference.index)
    different = ~(got.eq(reference) | (got.isna() & reference.isna()))
    print("unequal", different.sum().to_dict())
    delta = (got[fields] - reference[fields]).abs()
    print("above 1e-10", (delta > 1e-10).sum().to_dict(), "max", delta.max().to_dict())


compare(old)
if len(sys.argv) > 2:
    saved = Path(sys.argv[2])
    if saved.exists():
        compare(pd.read_parquet(saved, use_threads=False))
    else:
        got.to_parquet(saved)
