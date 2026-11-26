"""Fix-18 Stage 1a: the exact first-order term on longitudinal-mtp's classifier_route draws.

usage (from cleverly-tmle, PYTHONPATH=.): python eif_classifier_route.py OUTDIR
That cell fits OracleLogOdds("up") with both outcome regressions correct, n = 2,000, R = 2,000.
Writes P_n D0 and the row variance of the exact contrast EIF (up vs natural) per replicate."""
import sys
import pandas as pd
from tests.studies import longitudinal_mtp_properties as P
from tests.studies import longitudinal_mtp_common as c

rows = []
for rep in range(2000):
    fr = c.sample_continuous(2000, P._seed("interval_calibration", "classifier_route", rep))
    d = c.continuous_eif("up", fr) - c.continuous_eif("natural", fr)
    rows.append(dict(replicate=rep, pn_c_up=d.mean(), var_c_up=d.var(ddof=1)))
pd.DataFrame(rows).to_csv(f"{sys.argv[1]}/eif_classifier_route.csv", index=False)
