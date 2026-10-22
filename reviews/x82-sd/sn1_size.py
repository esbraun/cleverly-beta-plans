import sys, time
sys.path.insert(0,'src'); sys.path.insert(0,'.')
from tests.diagnostics.x82_sl_sizing import run
import pandas as pd
rows=[]
for d in range(4):
    t=time.perf_counter(); rows += run.probe("SN1", d); print(d, time.perf_counter()-t, flush=True)
t=pd.DataFrame(rows); print(t.to_string()); print(t.groupby("quantity")["shift"].agg(["mean","std"]))
