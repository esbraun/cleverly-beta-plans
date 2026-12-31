from base import *
import time
for k in (5,6,10,15,20,30,50,300):
    sizes=np.array([[sum(j<k) for _,j in random_partition(n,5,seed=i)] for i in range(1000)])
    print(k, (sizes.min(1)>0).sum(), *((sizes.min(1)==m).sum() for m in (1,2,3)))
for m in (1,2,3,5,10):
    z=d.iloc[:20*m].copy()
    for t in [('ey_obs','ey1','ey0','ate'),('att','atc')]:
        for scheme in ['pooled','fold']:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                try:
                    start=time.process_time()
                    b=fit(z,estimands=t,n_folds=20,cv_evaluation=True,targeting_scheme=scheme,g_bounds=(.05,.95)).single()
                    print(m,t,scheme,time.process_time()-start)
                    for k,v in b.estimates.items():
                        print(k,v.psi,v.std_error,v.ci,v.inference,getattr(v,'support',None), b.cv_targeting.pooled[k].ci)
                except Exception as e:print(m,t,scheme,type(e).__name__,str(e)[:180])
                print(len(caught),set(str(w.message)[:100] for w in caught))
