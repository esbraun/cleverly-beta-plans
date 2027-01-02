import sys; import os; sys.path.insert(0,os.path.join(os.environ["PROBES"],"../probes"))
import os; os.chdir(os.path.dirname(os.environ["TMLE"]))
from repro import *
import io,contextlib
x = np.array([[1,0,0,0],[1,2e-10,0,0],[1,-2e-10,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,.9994]])
def design(l,time,h):
    v,w=h.V.to_numpy(int),h.W.to_numpy(int)
    return x[np.where(w,3,v) if l=="r" else np.where(w,4+v,2)]
for s in (0,1,2,3):
    z=t["panel"](); z.loc[z.index>=80,"W"]=0
    m=(z.W==1)&(z.A==1)
    if s: z.loc[m,"Y"]=np.random.default_rng(s).uniform(0,10,m.sum())
    with contextlib.redirect_stdout(io.StringIO()): r,e=inspect(z,design,("first","second","third","fourth"))
    print(s,int(m.sum()),repr(e.psi),e.ci,r.estimates["msm_regimen[second]"].psi)
