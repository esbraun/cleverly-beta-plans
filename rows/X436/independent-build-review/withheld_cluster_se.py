# withheld cluster SE: padded vs deleted with unequal cluster weights; MSM joint cov; panel cells absent
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, tests.unit.test_positive_observations as T
from cleverly.longitudinal import LTMLE
orig=pd.DataFrame
def run(k):
    import cleverly.longitudinal as L
    class E(L.LTMLE):
        def fit(self,f,**kw):
            f=f.copy(); r=np.random.default_rng(5).uniform(.3,3,len(f)//4+1); f["wt"]=f["wt"]*r[f["cl"]]
            return super().fit(f,**kw)
    return T.fit(k,cluster=True,mixed=True,q=.85,engine=E)
a,b=run(0),run(80)
for k in a.estimates: print(k,a[k].inference,a[k].plugin_std_error,b[k].plugin_std_error/a[k].plugin_std_error-1)
