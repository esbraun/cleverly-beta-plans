import json, numpy as np, pickle
import tests.canonical.riesz_equivalence as h
from cleverly.riesz import min_distance as md
import tests.unit._riesz_dense as dz
CAP={}
orig=md.coordinate_descent
def wrap(g,m,r,start=None,**k):
    s=orig(g,m,r,start,**k)
    key=(h._STATE.pipeline,len(h._STATE.calls))
    if key[1]==9: CAP.setdefault(key,[]).append((np.array(g),np.array(m),np.array(r),None if start is None else np.array(start),s.sweeps,s.converged))
    return s
md.coordinate_descent=wrap; dz.coordinate_descent=wrap
h.install()
t=next(t for t in h.tasks('riesz_weak_overlap') if t.phase=='property' and json.loads(t.name)[2][0][:3]==['reported','severe_n2000',604])
draw,fit=h._fitter(t); frame=draw()
for name in ('streamed','dense'):
    h._pipeline(name,frame,fit)
pickle.dump(CAP,open('/tmp/claude-0/-home-user/f935d3b4-3588-519d-b6a5-621bd462ab68/scratchpad/cap604.pkl','wb'))
