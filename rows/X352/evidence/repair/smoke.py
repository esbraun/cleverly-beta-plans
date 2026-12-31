from pathlib import Path
import time
import pandas as pd
from tests.studies import policy_ratio_interval as study

assert study.SMOKE_SEED == 935202
rows = []
for cell in study.READS:
    if cell not in study.MEDIATION:
        continue
    cpu, wall = time.process_time(), time.perf_counter()
    for index in range(5):
        rows.extend(study.run_key(cell, index, smoke=True))
    print(cell, 5, round(time.process_time()-cpu, 4), round(time.perf_counter()-wall, 4))
data = pd.DataFrame(rows)
data.to_csv(Path(__file__).with_suffix(".csv"), index=False, lineterminator="\n")
print(data.groupby(["cell", "read", "label"]).covered.agg(["size", "mean"]))
assert len(data)==50 and not data.lost.any()
