"""Run from paired checkouts, PYTHONPATH=tmle/src:tmle. Review seeds only."""
import sys, os, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'X399/independent-plan-review'))
import untilted as u

start = time.process_time()
for name in ('few', 'ref_p2'):
    rows = [z for i in range(int(sys.argv[1])) for z in u.run((name,i))]
    d = pd.DataFrame(rows, columns='law target truth label inf hit above below'.split())
    print(d.groupby(['law','target','label','inf']).hit.agg(['size','sum','mean']))
    print(d.groupby('target')[['above','below']].sum(),time.process_time()-start,flush=True)
