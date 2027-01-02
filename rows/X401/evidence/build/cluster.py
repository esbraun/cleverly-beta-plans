from tests.unit.test_msm_event_visits import *
from cleverly.longitudinal import estimator
warnings.simplefilter('ignore')
orig=estimator._msm_event_hits
for n in [600,120,20]:
 for weighted in [False,True]:
    d=sample(6)
    if weighted:d.wt=1+d.W
    d['g']=np.arange(600)%n
    for gate in [orig,lambda *a:[]]:
        estimator._msm_event_hits=gate
        e=fit(d,SDR,options={} if n==600 else {'id':'g'}).estimates[A]
        print(n,weighted,e.inference,e.variance,e.effective_df,e.plugin_interval)
