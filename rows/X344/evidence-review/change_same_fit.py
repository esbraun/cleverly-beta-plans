import numpy as np, warnings; warnings.simplefilter("ignore")
import tests.unit.test_model_columns as m, time
o=m._dose_frame
for n,k,degs in [(2000,4,(2,(2,2))),(3000,7,(2,(2,2))),(2000,13,(3,(3,3)))]:
    m._dose_frame=lambda a,n=n:o(a,n)
    for d in degs:
        t=time.time(); f=m._dose_fit(k,d,1,density_bins=k)
        b=m.omitted_variable_bounds(f,"ey_policy[+1]",cf_y=.3,cf_d=.2,level=.95)
        print(n,k,d,"rec",f.config.fitted_columns,"lic",b.limit_reading.licensed,b.ci_lower,b.ci_upper,round(time.time()-t,1),flush=True)
