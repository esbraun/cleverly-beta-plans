"""Five laws with no covariate effect and unequal arms, stored as parts2.parquet. Run in this folder."""

import sim, numpy as np, pandas as pd
from multiprocessing import Pool
sim.LAWS={"10v0":(-3.9,-40.,1000),"10v1n":(-3.9,-6.2,1000),"20v2":(-3.95,-6.3,2000),"50v0":(-3.9,-40.,5000),"100v5":(-3.2,-6.3,5000)}
sim.law=lambda w,c1,c0:(0*w[0]+.5,sim.expit(c1+0*w[0]),sim.expit(c0+0*w[0]))
if __name__=="__main__":
    J=[(l,s) for l,k in (("10v0",2500),("10v1n",2500),("20v2",2500),("50v0",1200),("100v5",1500)) for s in range(k)]
    with Pool(4) as p: rows=[r for x in p.imap_unordered(sim.one,J,chunksize=10) for r in x]
    d=pd.DataFrame(rows); d.to_parquet("parts2.parquet")
    import rules; rules.LAWS=sim.LAWS; rules.truth=sim.truth; rules.S=tuple(np.round(np.geomspace(.03,.8,16),4))
    for tag,x in (("rep",d[(d.scale=='range_logit')&(d.status=='influence_curve')&(d.name=='ey1')]),("sup",d[(d.scale=='range_logit')&(d.status=='influence_curve')&(d.name=='ey1')&(d.label=='supported')])):
        r=rules.run(x); r=r[r.N>300]; R=['old','normal','joined','floor','proj']
        print(tag); print(r.groupby(['lev','law','side'])[R].min().round(3).to_string()); print(r.groupby(['lev','law'])[['N','rho']+['len_'+a for a in R]].mean().round(2).to_string())
        r.to_csv('s2-%s.csv'%tag,index=False)
