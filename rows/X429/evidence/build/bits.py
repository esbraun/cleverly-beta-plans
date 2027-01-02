import hashlib, warnings
import numpy as np
from tests.unit import _capability_sweep_support as s
from tests.unit.test_estimator_invariances import metadata,stored,values
from cleverly.fluctuation import mechanism as m

def digest(x):
    return hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()).hexdigest()

def fit(case,c):
    d=s._missing_frame() if case=="missing" else s._linear_frame()
    d.Y=d.Y*c
    if case=="missing": return s._missing_drtmle(d)
    if case=="ipsi": a=s.TMLE(**s.linear_in_sample(incremental=[s.Incremental(2.)]))
    elif case=="ordinary": a=s.TMLE(**s.linear_in_sample())
    elif case=="complete": a=s._iptw(estimands=("ey_obs",))
    elif case.startswith("one"):
        a=s._iptw(form="one_step",random_state=1)
        if case=="one-known":
            d=s.known_mechanism.point_frame()
            d.Y=d.Y*c
            return a.fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],
                treatment_probabilities=d[["p0","p1"]].to_numpy()).single()
    else: a=s.DRTMLE(**s.linear_in_sample(reduced_outcome_learner=s.LinearRegression(),
        reduced_treatment_learner=s.LogisticRegression(max_iter=1000)),
        effect_modification=s._projection() if case=="projection" else None,
        **(dict(estimands=("ate",)) if case=="dr" else {}))
    return a.fit(d,outcome="Y",treatment="A").single()

for case in ("ipsi","dr","projection","missing","ordinary","complete","one","one-known"):
    for c in (1.,1e-4,1e6):
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            f=fit(case,c)
            print(case,c,metadata(f),stored(f))
            for key,e in f.estimates.items():
                x,r=values(e)
                print(key,metadata(e),stored(e),r,digest(x),digest(f.influence_curves.get(key,[])))
            print([(w.category.__name__,str(w.message)) for w in ws])
a=np.arange(60)%3
g=np.tile([.25,.35,.4],(60,1))
w=np.ones(60)
h=np.tile([1.,2.,3.],(60,1))
for z in (m.solve_multinomial_mechanism(a,g,h[:,:,None],w),
          m.solve_armwise_bounded_mechanism(a,g,h,w,(0.,1.,2.),bounds=(.1,.9))):
    print(z.failure,digest(z.epsilon),digest(z.propensity),z.relative_score)
from tests.unit.test_estimator_invariances import prepare,fit as battery_fit
for name in ("ctmle_ordered","atmle","ordinary"):
    for c in (1.,1e-4):
        d=prepare(name,"scale")
        d.Y*=c
        f,ws,assignments=battery_fit(name,"scale",d)
        print(name,c,metadata(f),stored(f),ws)
        for key,e in f.estimates.items():
            x,r=values(e)
            print(key,metadata(e),stored(e),r,digest(x))
