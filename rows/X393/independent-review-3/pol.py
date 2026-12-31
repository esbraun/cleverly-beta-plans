"""Plan's policy fixture and isotonic seed 400 on the tree in PYTHONPATH."""
import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]/"probes"))
src=open(__import__("pathlib").Path(__file__).resolve().parents[1]/"probes"/"rates3.py").read().split("def row(")[0].replace("import *","import *",1)
exec(src)
from final3 import witness
import cleverly; print(cleverly.__file__)
for s in range(39310,39322):
    x,refs,ws=run(*policy(s))
    e=list(x.estimates.values())[0]
    print(s,x.converged,len(ws),[i for i,z in enumerate(refs) if witness(z)],round(e.std_error,6),e.supplies_inference)
