import warnings, time, sys; warnings.simplefilter('ignore')
import pandas as pd
from tests.studies import separable_effects as s
c=pd.read_csv('tests/canonical/separable_effects/convergence.csv')
bad=c.loc[c.converged==0,'replicate'].tolist()[:int(sys.argv[1])]
for r in bad:
    t=time.time(); frame,_=s.draw_scenario('cross_fitted', s.STUDY.n, r)
    res=s.fit(frame,'cross_fitted'); print(r, s.convergence(res), round(time.time()-t,1), flush=True)
