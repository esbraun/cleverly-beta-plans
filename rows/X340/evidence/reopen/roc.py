import pandas as pd,numpy as np
o='/tmp/ev/out/'; X=[]
# harmful: old rule shows (clip<=.05), no raw 0, R<.95
for f in ('c1_4000','c2_4000','c2_12000','c5_1500','c5_4000','c5_16000','d1_16000'):
    d=pd.read_parquet(o+f+'_a.parquet'); X.append(d.assign(cell=f))
h=pd.concat(X); h=h[(h['clip']<=.05)&(h.R>0)]
g=pd.concat([pd.read_pickle(f'/tmp/x340-ireview/fc_k2_l3_{c}_end_30.pkl') for c in ('censored','none')]); 
g=g[(g.old==0)&(g.R>0)]
print('few-cluster n',len(g))
for (c,e),s in h.groupby(['cell','est']):
    if s['cov'].mean()>.92: continue
    row=[c,e,len(s),round(s['cov'].mean(),3)]
    for k in (.95,.9,.85,.8,.7,.6): row.append(f"{(s.R<k).mean():.2f}")
    print(*row)
print('few-cluster withheld at cut',[f"{k}:{(g.R<k).mean():.3f}" for k in (.95,.9,.85,.8,.7,.6)])
