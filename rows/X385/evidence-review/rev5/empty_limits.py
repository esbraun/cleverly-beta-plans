import numpy as np,pandas as pd,warnings; warnings.simplefilter("ignore")
from tests.studies import few_cluster_point_estimands as S
rng=np.random.default_rng(1)
name,J="equal10",8
for i in range(4000):
    f=S.draw(name,J,"regime",S.draw_seed(name,"regime",J,i,"property")); y=f.Y.to_numpy();a=f.A.to_numpy()
    if any(np.ptp(y[a==b])==0 for b in(0,1)): break
f=f if any(np.ptp(y[a==b])==0 for b in(0,1)) else f.assign(Y=np.where(a==1,0,y))
r=S.fit_result("tmle_fold_evaluated_known","regime",name,f,J)
for k,e in list(r.estimates.items())[:14]: print(k,e.inference,e.plugin_std_error,e.plugin_interval)
