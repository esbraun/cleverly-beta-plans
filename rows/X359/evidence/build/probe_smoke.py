"""Two draws per finite probe, no limit fit. Full blocks replace the smoke before declaration."""
from pathlib import Path
import cleverly,time
import pandas as pd
from tests.studies import projection_methods_limit as limit
print(Path(cleverly.__file__).relative_to(Path.cwd()))
old=limit.version(pd.read_parquet(limit.PROBES))
history=limit.version(pd.read_csv(limit.LIMIT,dtype=str,keep_default_na=False))
history.loc[history.commit=="","commit"]=limit.HISTORY
new=[]
total=0
for mode,count in limit.probe_modes().items():
    start=time.process_time()
    for r in range(2):
        new.extend(limit.probe_rows(mode,r))
    seconds=(time.process_time()-start)/2
    total+=seconds*count/3600
    print(mode,count,seconds)
print("finite probe CPU hours",total)
rows=pd.DataFrame(new).loc[:,list(limit.PROBE_COLUMNS)].sort_values(["mode","replicate","term"])
source="aa4adcf4 + working tree smoke"
combined=pd.concat([old.assign(version="history",commit=limit.HISTORY),rows.assign(version="one_pass",commit=source)],ignore_index=True)
pd.testing.assert_frame_equal(limit.version(combined)[list(old.columns)],old)
combined.to_parquet(limit.PROBES,index=False)
summary=limit._long(limit.probe_summary(rows))
pd.concat([history.assign(version="history"),summary.assign(version="one_pass",commit=source)],ignore_index=True).to_csv(limit.LIMIT,index=False,lineterminator="\n")
