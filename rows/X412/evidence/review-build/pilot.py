import sys,warnings,time;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np
from tests.studies.interval_laws import fit_law
from tests.studies.interval_screen import LAWS
D=int(sys.argv[1]);K=int(sys.argv[2])
for l in sys.argv[3:]:
    t=time.time();o=[];al=[]
    for i in range(K):
        f,n=fit_law(l,np.random.default_rng([77,i]),i)
        c=f.check_interval(n,n_draws=D,random_state=i);o.append(min(r.coverage for r in c.rows));al.append(min(r.shown/D for r in c.rows))
    print(l,"lowest",np.round(o,2),"min shown",min(al),round(time.time()-t),"s",flush=True)
