import warnings; warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg")
from cleverly.sensitivity.missingness import missingness_tilt, tipping_interval_reading
from cleverly.plotting._core import *
import cleverly.plotting as P
from tests.studies import missingness_tilt_inference as S
from dataclasses import replace
frame,_=S.draw_from_seed(S.IN_SAMPLE,4000,48937)
r=S.fit(frame,S.IN_SAMPLE)
print(r.support if hasattr(r,'support') else '', {n:(e.inference) for n,e in r.estimates.items()})
for g in ([1.],[5.],[-2.],[5.,-2.,1.],None):
    t=missingness_tilt(r,g,estimands=["ate"]); print(g,t.level,[(n,x.rung,x.licensed) for n,x in t.readings],t.descriptive, [n.text[:60] for n in t.summary().notes if n.kind=="warning"], list(P.notes(t.plot())))
for d in ({0:1.,1:1.},{0:0.,1:1.}):
    print(d,missingness_tilt(r,[1.],estimands=["ate"],arm_gamma=d).descriptive)
