"""Fix-4 S2 pilot (plan 5.2): 400 draws of each DR-TMLE cell of clustered-few-cluster-tmle.

Fits the study's own ``drtmle_crossfit`` construction (``_cell_rows``, which also checks the
reported df) under the shipped code, on the separate stream ``pilot``:
``stream_seed(STUDY, "pilot", f"{sizes}/J{J}", r)``, never the study's ``few_cluster`` stream.
Writes the replication rows (positive, IID control, normal arms) and the failures per cell.

    OMP_NUM_THREADS=1 PYTHONPATH=<cleverly-tmle> python s2_pilot.py OUT sizes:J [sizes:J ...]
"""

import sys
import time
import traceback
import warnings

import pandas as pd

from tests.studies import clustered_few_cluster_properties as props
from tests.studies.clustered_few_cluster_tmle import STUDY
from tests.studies.evidence.seeds import stream_seed

DRAWS = 400
FIT = "drtmle_crossfit"
warnings.simplefilter("ignore")
out = sys.argv[1]
for spec in sys.argv[2:]:
    sizes, clusters = spec.split(":")
    clusters = int(clusters)
    rows, failures = [], []
    start = time.time()
    for replicate in range(DRAWS):
        seed = stream_seed(STUDY, "pilot", f"{sizes}/J{clusters}", replicate)
        frame = props.draw(sizes, clusters, seed)
        try:
            rows.extend(props._cell_rows((sizes, clusters, replicate, FIT, DRAWS), frame))
        except Exception as error:  # a failed fit is a lost replication, recorded
            failures.append({"replicate": replicate, "error": repr(error)[:300]})
            traceback.print_exc(limit=1)
        if replicate % 50 == 49:
            print(f"{spec} {replicate + 1} draws {time.time() - start:.0f}s", flush=True)
    pd.DataFrame(rows).to_parquet(f"{out}/{sizes}_J{clusters}.parquet")
    pd.DataFrame(failures, columns=["replicate", "error"]).to_csv(
        f"{out}/{sizes}_J{clusters}_failures.csv", index=False
    )
    print(f"{spec} done: {len(rows)} rows, {len(failures)} failures, {time.time() - start:.0f}s",
          flush=True)
