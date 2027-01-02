import sys,warnings
import numpy as np
from tests.unit import _capability_sweep_support as s
import cleverly.estimators.targeting as t
warnings.simplefilter("ignore")
def spy(fn):
    def call(a,g,h,w,**kw):
        line=sys._getframe(1).f_lineno
        z=fn(a,g,h,w,**kw)
        seen.setdefault(line,[]).append((abs(h).max(),z.relative_score))
        return z
    return call
t.solve_mechanism=spy(t.solve_mechanism)
t.solve_bounded_mechanism=spy(t.solve_bounded_mechanism)
for case in ("ipsi","dr","projection","missing"):
    for c in (1e-4,1,1e6):
        seen={}
        d=s._missing_frame() if case=="missing" else s._linear_frame()
        d.Y=d.Y*c
        try:
            if case=="missing": f=s._missing_drtmle(d)
            else:
                if case=="ipsi": a=s.TMLE(**s.linear_in_sample(incremental=[s.Incremental(2.)]))
                else:
                    a=s.DRTMLE(**s.linear_in_sample(reduced_outcome_learner=s.LinearRegression(),
                        reduced_treatment_learner=s.LogisticRegression(max_iter=1000)),
                        effect_modification=s._projection() if case=="projection" else None,**(dict(estimands=("ate",)) if case=="dr" else {}))
                f=a.fit(d,outcome="Y",treatment="A").single()
            print(case,c,[e.psi/c for e in f.estimates.values()][:2],
                  {k:(len(v),v[0][0],v[-1][1]) for k,v in seen.items()})
        except Exception as e: print(case,c,type(e).__name__,str(e)[:200])
