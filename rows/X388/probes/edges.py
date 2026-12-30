import numpy as np
from stable import *
from cleverly.estimators.serialize import dumps,loads
from tests.unit import test_projection_fold_rank as t
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from time import process_time

def ranks():
    z,v=np.random.default_rng(388).normal(size=(2,1200))
    for name,y in [('copy',2*z),('near',2*z+1e-7*v),('rounded',np.round(2*z,6)),
                   ('different',2*z+1e-3*v),('constant',np.full_like(z,310.))]:
        refused=[]
        for u in 10.**np.arange(-12,13):
            x=np.column_stack([np.ones(len(y)),z,u*y])
            try: check(x.T@x,['1','z','y'])
            except DataError as e: refused.append(str(e).split('(reciprocal')[0])
        print(name,len(refused),len(set(refused)))
    for a in (49999.,50001.):
        x=np.column_stack([np.ones(len(z)),a+np.tile([-1,1],600)])
        g=x.T@x
        try: check(g,['1','V']); verdict='pass'
        except DataError: verdict='refuse'
        print(a,1/np.linalg.cond(g/np.sqrt(np.outer(g.diagonal(),g.diagonal()))),verdict)

def routes():
    r=np.random.default_rng(388)
    d=t.frame([0]).assign(wt=np.arange(t.N)%4,cl=np.arange(t.N)//4)
    z=r.normal(size=t.N)
    for name,columns,settings in [('cluster',{'id':'cl'},{}),('zero',{'weights':'wt'},{}),
        ('repeat',{},dict(repeats=2,targeting_scheme='fold')),('constant',{},dict(q_bounds=None)),('zero_only',{'weights':'wt'}, {})]:
        for s in [1.,1e-12,1e12]:
            data=d.assign(V=s*((d.wt==0)*z if name=='zero_only' else z))
            if name=='constant': data=data.assign(Y=1.)
            try:
                b=t.fit(data,columns=columns,outcome_learner=make_pipeline(StandardScaler(),LinearRegression()),**t.contrast(),**settings).single()
                x=loads(dumps(b))
                e=list(x.estimates.values())[-1]
                print(name,s,e.psi*s,np.array(e.ci)*s,e.support.label)
            except Exception as exc: print(name,s,type(exc).__name__,str(exc)[:120])
if __name__=='__main__':
    start=process_time()
    patch()
    ranks()
    routes()
    print('CPU seconds',process_time()-start)
