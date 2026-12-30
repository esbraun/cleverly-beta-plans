import time
from pathlib import Path
import cleverly
print(Path(cleverly.__file__).relative_to(Path.cwd()),flush=True)
from tests.studies import projection_methods as s,projection_methods_properties as p
from tests.canonical.projection_methods.regenerate import smoke_primary
total=0.
for label,n in [(g.label,g.replicates) for g in s.GROUPS]+[("primary",s.PRIMARY_REPLICATES)]:
    t=time.process_time()
    if label=="primary":
        rows=smoke_primary(2)
    else:
        rows=p.generate_property_rows(budget=2,groups=(label,),stream="smoke",n_jobs=1)
    seconds=(time.process_time()-t)/2
    assert len(rows)>0 and rows.estimate.notna().all()
    print(label,len(rows),"seconds",round(seconds,5),"cpu hours",round(seconds*n/3600,4),flush=True)
    total+=seconds*n/3600
print("total hours",total)
