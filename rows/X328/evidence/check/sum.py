import glob,pandas as pd,numpy as np
for f in sorted(glob.glob('raw/*.csv')):
    d=pd.read_csv(f); k=f.split('/')[-1][:-4]
    if k.startswith('t'):
        g=d.assign(z=d.drift/d.sd).groupby('gamma'); print(k,g.agg(n=('z','size'),z=('z','mean'),e=('z','sem'),cov=('covered','mean')).round(4).to_dict('index'))
    elif k.startswith(('r','g')):
        d=d[d.level!=.975]; g=d.assign(z=d.drift/d.sd).groupby(['estimand','strength','end'])
        print(k); print(g.agg(n=('z','size'),z=('z','mean'),e=('z','sem'),cov=('covered','mean')).round(4).to_string())
    elif k.startswith('op'):
        out={}
        for c in ('drift','updrift_default','updrift_measured'):
            z=d[c]/d.sd; out[c]=(round(z.mean(),4),round(z.sem(),4))
        print(k,len(d),out,'cover up',d['covered_upper_default_0.95'].mean(),d['covered_upper_measured_0.95'].mean())
