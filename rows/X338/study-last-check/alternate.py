from tests.studies import _msm_cumulative_bound_law as l
from threadpoolctl import threadpool_info
import os,json
from pathlib import Path
print([(lib.get("architecture"),lib["num_threads"]) for lib in threadpool_info()])
a={k:float(l.truth(k)[l.TERMS[k]]) for k in l.STREAMS}
path=Path("scratch/truths.json")
if 'OPENBLAS_CORETYPE' not in os.environ: path.write_text(json.dumps(a))
else:
 b=json.loads(path.read_text())
 print([(k,v,b[k]) for k,v in a.items() if b[k]!=v])
 Path("scratch/other.json").write_text(json.dumps(a))
