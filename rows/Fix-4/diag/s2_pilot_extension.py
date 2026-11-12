"""Fix-4 S2 pilot extension (design review finding 3), the reviewer's probe loop.

Ran as three processes over r = 400 to 1199 with ``drtmle_crossfit,tmle_crossfit`` (equal10,
J = 10), and over r = 0 to 399 with ``tmle_crossfit`` for both J = 10 size laws, on the pilot
stream. Rows: ``diag/pilot/extension/*.parquet``.

    PYTHONPATH=<cleverly-tmle> python s2_pilot_extension.py sizes J lo hi out fits
"""
import sys, warnings
import pandas as pd
warnings.simplefilter("ignore")
from tests.studies import clustered_few_cluster_properties as props
from tests.studies.clustered_few_cluster_tmle import STUDY
from tests.studies.evidence.seeds import stream_seed
sizes, J, lo, hi, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rows = []
for r in range(lo, hi):
    frame = props.draw(sizes, J, stream_seed(STUDY, "pilot", f"{sizes}/J{J}", r))
    for fit in sys.argv[6].split(","):
        rows.extend(props._cell_rows((sizes, J, r, fit, 400), frame))
pd.DataFrame(rows).to_parquet(out)
