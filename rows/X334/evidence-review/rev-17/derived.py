from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly._support import experimental_for
d,_=h.draw_from_seed("multinode",2000,73103)
r=h.LTMLE(h.regimens(),reference=h.REFERENCE,n_folds=2,repeats=2,
    simultaneous=False,survival_model="hazard",targeting=h.ALGORITHM,
    tol=h.TOL,random_state=0,**h.learners("both_correct")).fit(d,**h.law.LAW.columns())
k=h.contrast_name("policy",3)
def stamp(draw):
    e=draw.estimates[k]
    f=e.std_error/e.variance**.5
    print(round(f,5),e.support.label)
    if f>1.3000000013:
        e=replace(e,support=experimental_for(e.support,"Flagged."))
    return replace(draw,estimates={**draw.estimates,k:e})
for x in (replace(r,repeats=tuple(map(stamp,r.repeats))),r):
    try:
        y=x.contrast(lambda v:2*v[0],[k],name="double")
        print(y.support.label,round(y.psi,6),y.components)
    except ValueError as err: print(str(err))
