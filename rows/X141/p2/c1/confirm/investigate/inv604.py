import json, numpy as np
import tests.canonical.riesz_equivalence as h
from cleverly.riesz import min_distance as md
import tests.unit._riesz_dense as dz
LOG=[]
orig=md.coordinate_descent
def wrap(g,m,r,start=None,**k):
    s=orig(g,m,r,start,**k)
    LOG.append((h._STATE.pipeline, len(h._STATE.calls), s.sweeps, s.converged, g.shape[0], float(np.min(r)), float(np.linalg.cond(g)) if g.shape[0]<400 else None))
    return s
md.coordinate_descent=wrap; dz.coordinate_descent=wrap
h.install()
t=next(t for t in h.tasks('riesz_weak_overlap') if t.phase=='property' and json.loads(t.name)[2][0][:3]==['reported','severe_n2000',604])
draw,fit=h._fitter(t); frame=draw()
res={}
for name in ('streamed','small','dense'):
    LOG.clear(); out=h._pipeline(name,frame,fit); res[name]=list(LOG)
    print(name, 'calls', len(out['calls']), [ (c[0]['converged'],c[0]['selection_converged'],c[0]['c1']) for c in out['calls']])
# compare solve-by-solve on dense call index ordering: dense _STATE.calls length counter differs? print unconverged solves
for name,L in res.items():
    bad=[x for x in L if not x[3] or x[2]>2000]
    print(name, len(L), 'unconverged/long', bad[:20])
print('---call 9, r<0.035')
for name,L in res.items():
    print(name, [(x[2],x[3],round(x[5],4)) for x in L if x[1]==9 and x[5]<0.035])
print('---call 4, r<0.065')
for name,L in res.items():
    print(name, [(x[2],x[3],round(x[5],4)) for x in L if x[1]==4 and x[5]<0.065])
