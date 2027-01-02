from repro import fit, seed, SDR
from time import process_time
import numpy as np
start = process_time()
for opts in [{},dict(cluster=True),dict(engine=SDR),dict(mixed=True,q=.95)]:
    results = []
    for i in range(20):
        a,b = [fit(k,ordinary=True,s=seed+100+i,**opts) for k in (0,80)]
        x,y = [next(iter(z.estimates.values())) for z in (a,b)]
        u,v = [next(iter(z.fits.values())) for z in (a,b)]
        results.append([abs(x.psi-y.psi)/x.plugin_std_error,
                        abs(y.plugin_std_error/x.plugin_std_error-1)>1e-8,
                        x.inference!=y.inference,
                        u.scored_nodes[0].trained_on.sum()!=v.scored_nodes[0].trained_on.sum(),
                        x.inference=='trimmed_ratio_plugin',y.inference=='trimmed_ratio_plugin'])
    print('SUMMARY',opts,np.max(results,axis=0)[0],np.sum(results,axis=0)[1:],process_time()-start)
