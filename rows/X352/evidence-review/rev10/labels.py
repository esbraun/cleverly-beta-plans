from fits import *
import paf_tilt as pilot
from collections import Counter
counts=Counter()
def check(f,grid,estimands):
    rep=missingness_tilt(f,grid,estimands=estimands)
    if not counts:print('first',f['par'].support.label,f['par'].support.reason,[(m,v.sentence) for m,g,v in rep.readings if g==2])
    counts.update((row.estimand,row.gamma,row.interval_status) for row in rep.to_frame().itertuples() if row.gamma)
    return rep
pilot.missingness_tilt=check
for i in range(80):
    out=pilot.one((0,i))
    assert out[0][3]=='ok'
print(counts)
