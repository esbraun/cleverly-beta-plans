from fits import *
import paf_tilt as pilot
from collections import Counter
counts=Counter()
def check(f,grid,estimands):
    rep=missingness_tilt(f,grid,estimands=estimands)
    counts.update((m,f[m].support.label) for m in estimands)
    counts.update((row.estimand,row.gamma,row.interval_status) for row in rep.to_frame().itertuples() if row.gamma)
    return rep
pilot.missingness_tilt=check
print('P(>=13 treated events)',stats.binom.sf(12,3000,.04*(.7*.035+.5*.065)/2))
for k in [0,3]:
    counts.clear()
    results=[pilot.one((k,i)) for i in range(80)]
    print(k,counts)
    for gam in [-1,1,2]:
        rows=np.array([z[4:] for fit in results for z in fit if z[1]=='par' and z[2]==gam])
        print(gam,len(rows),1-rows[:,:2].sum()/80,1-rows[:,6:8].sum()/80)
