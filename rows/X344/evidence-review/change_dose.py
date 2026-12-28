import numpy as np, warnings; warnings.simplefilter("ignore")
import tests.unit.test_model_columns as m
o=m._dose_frame
for n,k,deg in [(2000,4,(2,2)),(2000,7,(2,2)),(3000,7,(2,2)),(5500,7,(2,2)),(3000,4,(2,2)),(2000,4,2)]:
    m._dose_frame=lambda a,n=n:o(a,n)
    try:
        with m._designs(m.LogisticRegression) as D: f=m._dose_fit(k,deg,1,density_bins=k)
        b=m.omitted_variable_bounds(f,"ey_policy[+1]",cf_y=.3,cf_d=.2,level=.95)
        r=max(m._rank_beyond(x,k) for x in D if x.shape[1]>2)
        full=max(np.linalg.matrix_rank(np.c_[np.ones(len(x)),x]) for x in D if x.shape[1]>2)
        print(n,k,deg,"rec",f.config.fitted_columns,"rank beyond",r,"full rank incl int",full,"lic",b.limit_reading.licensed,b.limit_reading.reason if hasattr(b.limit_reading,'reason') else '',flush=True)
    except Exception as e: print(n,k,deg,type(e).__name__,str(e)[:300],flush=True)
