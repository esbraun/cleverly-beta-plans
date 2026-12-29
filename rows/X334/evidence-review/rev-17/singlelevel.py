from cleverly.longitudinal.regimen import _nodes,NaturalCourse
try: _nodes("x",(1,NaturalCourse()),2)
except Exception as e: print(type(e).__name__,str(e)[:110])
from tests.studies import correlated_contrast_interval as c
import numpy as np,warnings
warnings.filterwarnings("ignore")
d,t,p,q,l,g=c._longitudinal("policy_pair",np.random.default_rng(170),3000)
for j in range(2):
    if j: d.A1=1; g=c.DummyClassifier()
    try:
        e,t=c._fit_longitudinal(d,t,p,q,l,g)
        print([[(i.raw.shape[1]) for i in x._record.population.nodes] for x in e.components],e.inference)
    except Exception as err: print(type(err).__name__,str(err)[:170])
for x in [[1.2175,1.347],[1.2,1.4],[1.2,1.400000002],[1.2,1.400000006],[1,1.61]]:
    print(x,np.median(x),np.median(x)>1.3*(1+1e-9))

