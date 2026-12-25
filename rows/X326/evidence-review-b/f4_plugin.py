"""The public 97.5% limit of a plug-in bound beside the end -/+ 1.96 SE of its study, and its coverage."""
import sys, warnings, time; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.stats import norm
from cleverly.sensitivity import omitted_variable as ov
from tests.studies import omitted_variable_bound_plugin as s
import inspect
reps=int(sys.argv[1]); base=int(sys.argv[2])
rows=[]; t=time.time(); z=norm.ppf(.975)
for r in range(reps):
    for sc in ("binary_logistic_crossfit","binary_logistic_ridge_crossfit"):
        fr,_=s.draw_from_seed(sc,1000,base+r); f=s.fit(fr,sc)
        for e in ("ate","att","atc"):
            try:
                b=ov.omitted_variable_bounds(f,e,cf_y=.5,cf_d=.5,level=.975,nu2_estimator="plugin"); lo,up=b.ci_lower,b.ci_upper
            except Exception as x: rows.append(dict(sc=sc,e=e,ref=1)); continue
            el=ov.sensitivity_elements(f,e,nu2_estimator="plugin"); ic=np.asarray(f[e].influence_curve); S=b.confounding_strength
            for side,end,lim in((-1,b.lower,lo),(1,b.upper,up)):
                c=ic+side*S*np.asarray(el.psi_max_bias); se=np.sqrt(np.sum(c**2))/len(c)
                rows.append(dict(sc=sc,e=e,ref=0,side=side,end=end,ratio=abs(lim-end)/(z*se),lic=b.limit_reading.licensed,lim=lim,rec=end+side*z*se,factor=(f[e].leverage.multiplier if f[e].leverage is not None else 1)))
    if time.time()-t>420: break
d=pd.DataFrame(rows); d.to_csv(f"data/f4_{base}.csv",index=False)
print("draws",r+1,time.time()-t, "refused",d.ref.mean())
print(d[d.ref==0].groupby(["sc","e","side"]).agg(ratio=("ratio","mean"),mn=("ratio","min"),mx=("ratio","max"),lic=("lic","mean"),fac=("factor","mean")).round(5).to_string())
