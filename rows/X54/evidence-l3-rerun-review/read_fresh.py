"""Read fresh.py's draws of one configuration by the study's rule at 8,000 draws."""
import sys,glob; sys.path.insert(0,'.'); import pandas as pd,numpy as np
from tests.studies import few_cluster_sequential as seq
d=pd.concat(pd.read_parquet(f) for f in glob.glob('WORK/out/*.parquet')); d['c']=d.cell.str.rsplit('__',n=1).str[0]; p=d[d.cell.str.endswith('t_reference')]; N=8000
for c,g in p.groupby('c'):
    lost=N-g.replicate.nunique(); g=g.assign(e=g.estimate-g.truth); s=g[g.std_error.notna()&g.trigger.fillna('').eq('')]; e,q=s.e,s.std_error
    r=dict(nb=len(g),be1=g.e.sum(),be2=(g.e**2).sum(),np=len(s),ps1=q.sum(),ps2=(q**2).sum(),pse1=(q*e).sum(),pse2=(q*e*e).sum(),emin=g.e.min(),emax=g.e.max(),scmin=q.min(),scmax=q.max(),sitmax=1.)|{f'pe{k}':(e**k).sum() for k in (1,2,3,4)}
    print(c.split('[')[1],'lost',lost,'withheld',len(g)-len(s),'coverage',round(g.covered.astype(float).sum()/N,4) if 'covered' in g else '','max SE/mean',round(q.max()/q.mean(),1),'C2 bound',round(seq.imputed_bounds(r,N,lost,seq.Z_FINAL,('C2',))['C2'],3))
