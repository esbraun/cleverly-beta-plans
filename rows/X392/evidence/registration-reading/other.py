from schema import *
import numpy as np, warnings,re
from scipy.stats import t,beta
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
f=Path('tmle/tests/diagnostics')
l=read(f/'x313_later_code','reading')
r=read(f/'x359_projection','reading')
for group in [l,l[~l.cell.str.contains('projection_log_ratio')],l[l.cell.str.contains('projection_log_ratio')]]:
    g=group.copy()
    g['fit']=g.cell.str.split('-').str[0]+'-'+g.cell.str.split('-').str[1]+'__'+g.cell.str.split('__').str[1]+'__'+g.clusters.astype(str)
    print(len(g),g.fit.nunique(),g.stands.sum(),g.withheld.max(),sum(g.draws==8000),g[g.draws==8000].coverage.min(),g.x343_draws.sum(),g.x343_hits_lost.sum(),g.x343_hits_lost.max(),g[g.x343_draws>0].fit.nunique())
    print(g.groupby(np.where(g.cell.str.startswith('drtmle'),'dr',np.where(g.cell.str.contains('learned'),'rule','coef'))).agg({'cell':'count','paired':'sum','hits_lost':'sum','hits_gained':'sum'}))
print(len(r),r.draws.value_counts(),r.lower.min(),r.bias_upper.max(),r.width_upper.max(),r.stands.sum(),r[r.draws==2000].width_upper)
x=pd.read_parquet(d/'replicates.parquet',use_threads=False)
e=x.estimate-x.truth
h=(x.ci_lower<=x.truth)&(x.ci_upper>=x.truth)
print('primary',len(x),x.n.describe(),e.mean(),e.mean()/e.std(),x.std_error.mean()/e.std(),h.sum(),h.mean(),x[h!=x.covered].shape,x[x.ci_lower==x.ci_upper][['replicate','covered']])
print(t.interval(.99,len(e)-1,loc=e.mean(),scale=e.sem()),beta.ppf(.005,h.sum(),len(h)-h.sum()+1),beta.ppf(.995,h.sum()+1,len(h)-h.sum()))
rep=read(d,'property-replacements')
print(len(rep),rep.replacements.sum(),rep.replacements.max())
print('keys',len(read(d,'property-timing')))
a=read(d,'property-failure-accounting')
print('lost >1%',a[a.rate>.01].cell.nunique(),a[a.rate>.01].gate_passed.sum())
for z in [b,d]:
    g=read(z,'point-floors')
    print(g.reds.sum(),g.unowned.sum())

