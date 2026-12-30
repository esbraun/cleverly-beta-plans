"""Locate positive controls among prefixes without changing the original data or seeds."""
from options import *
from tests.unit import test_repeated_outcome_container as rep
for repeated in (False,True):
    d=rep.panel() if repeated else make_longitudinal(n=400,seed=0)[0]
    for size in [len(d),200,150,120,100,90,80,70,60,50,40,30]:
        try:
            model=rep._fresh(IPSI) if repeated else IPSI(TILTS,**longitudinal_learners())
            r=model.fit(d.iloc[:size],**(rep.ROLES if repeated else dict(outcome="Y",**LONGITUDINAL_NODES)))
            print(repeated,size,[(k,e._hidden,e._hidden_factor,e._added) for k,e in r.estimates.items() if e.components])
        except Exception as ex:print(type(ex),str(ex)[:90])
