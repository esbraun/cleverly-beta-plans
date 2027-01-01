"""Inspect live inference paths without replacing any arm floor."""
import gc
import time
import warnings
import traceback
from pathlib import Path

import cleverly
from tests.unit._capability_sweep_support import KINDS

print(Path(cleverly.__file__).relative_to(Path.cwd()))
start=time.process_time()
for index,(name,kind) in enumerate(KINDS.items()):
    with warnings.catch_warnings(record=True):
        try:
            fit=kind.fit()
            estimates=getattr(fit,"estimates",{})
            if not hasattr(estimates,"values"):
                estimates={}
            codes=sorted({c.code for v in estimates.values() for c in getattr(v,"cautions",())})
            print(index,name,len(estimates),",".join(codes),flush=True)
            del fit,estimates
        except Exception as error:
            last=traceback.extract_tb(error.__traceback__)[-1]
            print(index,name,"ERROR",type(error).__name__,last.name,last.lineno,str(error)[:100],flush=True)
    if index%5==0:
        gc.collect()
    if time.process_time()-start>150:
        break
print("CPU seconds",time.process_time()-start,"of",len(KINDS),"kinds")
