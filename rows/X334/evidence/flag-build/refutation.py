from options import *
from cleverly.validation.refute import refute
for n in (120,400):
    frame,_=make_longitudinal(n=400,seed=0)
    model=IPSI(TILTS,**longitudinal_learners())
    r=model.fit(frame.iloc[:n],outcome="Y",**LONGITUDINAL_NODES)
    k="ate_regimen[odds x2 vs natural course]"
    e=r[k]
    line(str(n),e)
    result=refute(r,estimand=k,tests=("subset",),n_replicates=3,random_state=0)
    print(str(result)[:450])
    assert r[k] is e

