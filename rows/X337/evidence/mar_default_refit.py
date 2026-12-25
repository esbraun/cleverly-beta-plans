import warnings,sys; warnings.filterwarnings("ignore")
import numpy as np
import cleverly.estimators._outcome_floor as of, cleverly.utils.bounds as b
import sys as _s; import cleverly.estimators; T=_s.modules["cleverly.estimators.tmle"]
from tests.studies import canonical_mar_attributable as A, canonical_mar_arm_indexed_cvtmle as S, canonical_mar_natural_course as N, canonical_mar_natural_course_cvtmle as C, mar_arm_indexed_laws as laws
i0=T.TMLE.__init__; AUTO=[False]; seen=[]
import functools
@functools.wraps(i0)
def init(self,*a,**k):
    if "alpha" in k: seen.append(k["alpha"])
    if AUTO[0] and k.get("alpha")==.9995: k["alpha"]="auto"
    return i0(self,*a,**k)
T.TMLE.__init__=init
jobs=[(A,s,lambda f,s=s:A.fit_cleverly(f,s)) for s in A.SCENARIOS]+[(S,s,lambda f,s=s:S.fit_cleverly(f,laws.BY_SCENARIO[s])) for s in S.SCENARIOS]+[(N,s,lambda f,s=s:N.fit_cleverly(f,s)) for s in N.SCENARIOS]+[(C,C.SCENARIO,lambda f:C.fit_cleverly(f))]
k=int(sys.argv[1]); R=int(sys.argv[2])
for m,s,fit in jobs[k::4]:
    d=0;w=0;lab=set()
    for r in range(R):
        f=m.draw_from_seed(s,m.PRIMARY_N,1000+r)[0]; out=[]
        for AUTO[0] in (False,True):
            x=fit(f); out.append(np.array([e.psi for e in x.estimates.values()])); al=x.fluctuations; 
            if AUTO[0]: fl=[v.outcome_floor for v in al.values()]; assert not any(z.every_step for z in fl); lab|={(z.lower,z.few_events) for z in fl}
            else: assert all(z.every_step for z in [v.outcome_floor for v in al.values()])
        d=max(d,np.max(np.abs(out[0]-out[1])))
    print(s,m.PRIMARY_N,R,"max move",d,lab,flush=True)
