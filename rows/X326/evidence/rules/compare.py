"""Compare eight rules on the stored parts of sim.py (cmp-a.csv) and sim_lopsided.py (cmp-b.csv). Run in this folder."""

import sim, rules, numpy as np, pandas as pd
R=['old','joined','floor','proj','M1','M2','P2','P3']
def show(d,tag):
    x=d[(d.scale=='range_logit')&(d.status=='influence_curve')]; r=rules.run(x); r=r[r.N>300]
    # leave out arms with under one outcome on average: their own interval fails
    print(tag); print(r.groupby(['lev','law','name'])[R].min().round(3).to_string()); print(r.groupby(['lev','law','name'])[['len_'+a for a in R]].mean().round(2).to_string())
    r.to_csv('cmp-%s.csv'%tag,index=False)
show(pd.read_parquet('parts.parquet'),'a')
sim.LAWS={"10v0":(-3.9,-40.,1000),"10v1n":(-3.9,-6.2,1000),"20v2":(-3.95,-6.3,2000),"50v0":(-3.9,-40.,5000),"100v5":(-3.2,-6.3,5000)}
sim.law=lambda w,c1,c0:(0*w[0]+.5,sim.expit(c1+0*w[0]),sim.expit(c0+0*w[0]))
rules.LAWS=sim.LAWS; rules.S=tuple(np.round(np.geomspace(.03,.8,16),4)); show(pd.read_parquet('parts2.parquet'),'b')
