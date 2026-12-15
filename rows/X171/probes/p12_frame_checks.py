"""X171 p12: the user's frame is not mutated (C3), and a first row starting after 0 with a valid
stop is refused with a message naming the start (C3).

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p12_frame_checks.py
"""
import sys, os, copy
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from tests.studies import continuous_time_longitudinal_law as laws

base = laws.sample_ct(600, 7)
COLS = dict(laws.COLUMNS)
cox = [CoxHazard("main")]

def est(cross_fit):
    lib = {} if cross_fit else dict(hazard_library=cox, visit_library=cox, censoring_library=cox)
    return ContinuousLongitudinalTMLE([10.0, 20.0], regimes={"always": 1, "never": 0},
                                      reference="never", causes=laws.CAUSES,
                                      cross_fit=cross_fit, random_state=0, **lib)

for cf in (False, True):
    frame = base.copy(deep=True)
    frame.index = frame.index + 1000  # non-default index
    snap = frame.copy(deep=True)
    attrs = copy.deepcopy(frame.attrs)
    est(cf).fit(frame, **COLS)
    same = frame.equals(snap) and list(frame.columns) == list(snap.columns) \
        and (frame.dtypes == snap.dtypes).all() and frame.index.equals(snap.index) \
        and frame.attrs == attrs
    print(f"cross_fit={cf}: frame unchanged = {same}")

d = base.copy()
first = d.groupby(COLS["id"]).head(1).index
ok = first[(d.loc[first, "stop"] > 0.5).to_numpy()][:20]
d.loc[ok, "start"] = 0.5
try:
    est(False).fit(d, **COLS)
    print("first row at 0.5 (valid stop): fitted, NOT refused")
except Exception as e:
    print(f"first row at 0.5 (valid stop): {type(e).__module__}.{type(e).__name__}: {str(e)[:300]}")
