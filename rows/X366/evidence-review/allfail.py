from base import *
folds=np.array([j for _,j in random_partition(n,10,seed=0)])
draws=np.array([np.random.default_rng(q).integers(n,size=n)
    for q in np.random.SeedSequence(0).spawn(30)])
for k in (12,20,50):
    eligible=lost=0
    for i in range(2000):
        w=r.permutation(np.arange(n)<k)
        if not w[folds].any(1).all(): continue
        eligible+=1
        if w[draws[:,folds]].any(2).all(1).any(): continue
        lost+=1
        if lost==1 and k==12: z=d.assign(w=w*1.)
    print(k,eligible,lost)
for B in (0,30):
    try:
        b=fit(z,t="ey_obs",cv_evaluation=True,n_folds=10,g_bounds=(.05,.95),
              n_bootstrap=B,n_jobs=1).single()
        v=b.estimates["ey_obs"]
        print(B,v.psi,v.std_error,v.ci,v.inference)
        if B: print(b.bootstrap.n_failed,np.isfinite(b.bootstrap.draws["ey_obs"]).sum())
    except Exception as e: print(type(e).__name__,str(e)[:80])
