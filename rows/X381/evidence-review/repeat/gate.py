import numpy as np,pandas as pd
from pathlib import Path
from types import SimpleNamespace
src=Path("plans/rows/X381/probes/fourth/replay_gates.py").read_text()
key=["property","cell","replicate"]
rng=np.random.default_rng(381)
rows=[dict(property="coverage",cell=c,replicate=i,estimate=rng.normal(),std_error=1.,covered=1,rejected=0) for i in range(2) for c in "ab"]
old=pd.DataFrame(rows)
def summary(d):
 return d.groupby(key[:2]).agg(passed=("covered","all"),coverage=("covered","mean"),se_ratio=("std_error","mean"),standardized_bias=("estimate","mean")).reset_index()
pr=SimpleNamespace(summarize_properties=summary)
import sys
sys.argv=["gate","fake","gates"]
span=dict(reduced=0,out_of_span=0.)
for mode in ["complete","failed","missing row","missing draw"]:
 R={("g",0):(rows[:2],span),("g",1):(rows[2:],span)}
 if mode=="failed":R["g",1]=("error",None)
 if mode=="missing row":R["g",1]=(rows[2:3],span)
 if mode=="missing draw":del R["g",1]
 print(mode)
 exec(src[src.index('key=['):])
 print("strict",not bad and not new.duplicated(key).any() and set(map(tuple,new[key].values))==set(map(tuple,old[key].values)))
