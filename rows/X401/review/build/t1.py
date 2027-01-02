import sys,json
from check import *; from both import panel; import cleverly
warnings.simplefilter("ignore"); o={}
for i in range(int(sys.argv[1]),int(sys.argv[2])):
    d=panel(i)
    if d.Y2[d.B==1].sum() or d.A[d.B==1].nunique()!=2: continue
    o[i]={k:[e.psi,e.plugin_std_error,*map(float,e.plugin_interval),e.supplies_inference] for k,e in fit(d,SDR).estimates.items()}
print(json.dumps([cleverly.__file__,o]))
