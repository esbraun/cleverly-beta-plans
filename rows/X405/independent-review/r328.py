"""Count withheld readings over the first 328 small_constant_effect draws of R. argv: part of 2."""
import sys, warnings, csv
import numpy as np
from tests.studies import learned_rule_optimal_regret_properties as r
part=int(sys.argv[1]); seen=[]
orig=r.law.reading
def read(e,*a):
    if e.inference=="separated_score_plugin": seen.append(float(e.plugin_std_error)); return None
    return orig(e,*a)
r.law.reading=read
warnings.simplefilter("ignore")
name="small_constant_effect"; cell=r.law.CELLS[name]
keys=[k for k in r.payloads(settings=(name,)) if k[1]<328][part::2]
for k in keys:
    seen.clear()
    try: r.law.measured(cell,r.law.draw(cell,k[3]),k[4])
    except Exception as x: print(k[1],type(x).__name__,str(x)[:90],flush=True)
    if seen: print("held",k[1],len(seen),flush=True)
print("done",len(keys))
