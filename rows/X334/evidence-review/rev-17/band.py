import warnings,numpy as np
warnings.filterwarnings("ignore")
from tests.studies import canonical_hazard_time_varying_multinode as h
rows=[]
for i in range(200):
    d,t=h.draw_from_seed("multinode",2000,175000+i)
    r=h.fit("multinode",d,simultaneous=True)
    b=r.simultaneous
    a=[e for e in r.estimates.values() if e.components]
    if b is None: continue
    clean=not any(e.std_error>1.3000000013*np.sqrt(e.variance) and len(e.components[0]._record.population.nodes)>1 for e in a)
    supported=clean and b.support.label=="supported"
    hit=all(lo<=t[k]<=hi for k,(lo,hi) in b.bands.items())
    rows.append([clean,supported,supported and hit])
print(len(rows),np.sum(rows,0))
