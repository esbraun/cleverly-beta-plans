import numpy as np, warnings; warnings.simplefilter("ignore")
from tests.unit import test_model_columns as m
def mk(decl, wide):
    class H(m.CosineCox):
        def cleverly_design_columns(self,p): return decl(p)
        def _wide(self,X): return wide(np.asarray(X,float))
    return H
cases={"W+AW1 (4 of p)":(lambda p:p, lambda X:np.c_[X[:,1:],X[:,0,None]*X[:,1:2]]),
"W+AW all":(lambda p:2*(p-1), lambda X:np.c_[X[:,1:],X[:,0,None]*X[:,1:]]),
"A+W":(lambda p:p, lambda X:X)}
s=m.pit_study
f0=s.draw("C",0,s.SMOKE_STREAM,"columns")
for k,(d,w) in cases.items():
    e=s.estimator("C",1); h=mk(d,w)(0); e.hazard_library=(h,)
    f=e.fit(f0,time="time",event="event",treatment=s.laws.TREATMENT,baseline=list(s.laws.COVARIATES))
    x=f0[[s.laws.TREATMENT,*s.laws.COVARIATES]].to_numpy()
    r=m.resolve("censored_pit","survival",m.censored_pit_configuration(f,"survival"))
    print(k,"recorded",f.record.hazard_columns,"rank",np.linalg.matrix_rank(h._wide(x)),"licensed",r.licensed,flush=True)
