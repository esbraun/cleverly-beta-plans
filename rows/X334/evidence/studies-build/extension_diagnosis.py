"""Descriptive comparisons only. Committed rows never enter the projection."""
from pathlib import Path
import pandas as pd
from scipy.stats import norm,fisher_exact
E=Path(__file__).resolve().parent
W=Path('../scratch/extension-design')
canonical=Path('tests/canonical/hazard_time_varying_multinode/property-replicates.parquet')
rows=[]
for size in (1000,2000,8000):
    k='root_n_and_efficiency-n_'+str(size)
    for phase,path in [('new',E/f'extension-{k}.parquet'),('joined',W/f'{k}.parquet'),('committed',canonical)]:
        if phase=='committed':
            d=pd.read_parquet(path,filters=[('property','=','root_n_and_efficiency'),('n','=',size)]).rename(columns={'cell':'name'})
        else:
            d=pd.read_parquet(path)
        for name,g in d.groupby('name'):
            x=g.estimate-g.truth
            z=x/g.std_error
            w=z.abs()<=norm.ppf(.975)
            h=g.covered.eq(1)
            rows.append(dict(name=name,phase=phase,n=len(g),mean_se=g.std_error.mean(),sd=x.std(),bias=x.mean()/x.std(),
                             ratio=g.std_error.mean()/x.std(),coverage=h.mean(),normal=w.mean(),
                             only_normal=(w&~h).sum(),only_actual=(~w&h).sum(),
                             below=(~h&(x>0)).mean(),above=(~h&(x<0)).mean()))
            pd.DataFrame(rows).to_csv(E/'extension-diagnosis.csv',index=False,lineterminator='\n')
print(pd.DataFrame(rows).round(5).to_string(index=False))
for k in ['thin_tilt','rare_tilt']:
    d=pd.read_parquet(W/f'{k}.parquet')
    print(k,d[['above','wald_above','reverse_above','wald_covered','length','wald_length','none_length','added']].mean())
    print((d.length/d.wald_length).mean(),(d.length/d.none_length).mean())
    for col in ['wald_above','reverse_above']:
        print(pd.crosstab(d.above,d[col]))
