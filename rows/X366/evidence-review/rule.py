from base import *
from cleverly.interventions.learned import LearnedRule
t="ey_learned_rule"
b=fit(d,t=t,learned_rule=LearnedRule())
b=b.single() if hasattr(b,"single") else b
for k in (0,1e-10):
    w=np.ones(n)
    w[fold(0)]=k
    data=b.data.with_weights(w,estimated=False)
    try:
        out=b.estimator.retarget(data,b.nuisance,estimands=(t,))[0]
        for v in out.values():
            print(k,v.psi,v.variance,v.std_error,v.inference)
    except Exception as e: print(type(e).__name__,str(e)[:75])
for k in (20,50,240):
    print(k,sum(any(not np.any(j<k) for _,j in random_partition(n,5,seed=i))
                for i in range(1000)))
