"""The 2,000 fresh draws beside the committed fits and the pilots of the same law, size, learner and estimand (n = 2,000, both models correct)."""
import sys
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import beta,binom,fisher_exact,chi2_contingency
B=sys.argv[1]+'/'  # the folder rows/X334/evidence/studies-build
d=pd.read_parquet(Path(__file__).with_name('fresh.parquet')).rename(columns=dict(est='estimate',se='std_error',cov='covered'))
c=pd.read_parquet('tests/canonical/hazard_time_varying_multinode/property-replicates.parquet'); c=c[c.n==2000]
cp=lambda h,n:(beta.ppf(.005,h,n-h+1),beta.ppf(.995,h+1,n-h))
for C in ('contrast','policy'):
    S={}
    for p,x in (('interval_calibration','correctly_specified'),('double_robustness','both_correct'),('root_n_and_efficiency','n_2000')): S['committed '+p]=c[(c.property==p)&(c.cell==f'multinode_{C}__{x}')]
    m=pd.read_parquet(B+'multinode.parquet'); m=m[m.name==('always' if C=='contrast' else 'policy')+' vs never @ t=3'] if ('always vs never @ t=3' in set(m.name)) else m[m.name.str.contains(('always' if C=='contrast' else 'policy')+' vs never @ t=3',regex=False)]
    m=m.assign(std_error=m.se,covered=(m.lower<=m.truth)&(m.truth<=m.upper)); S['pilot interval_calibration']=m
    for k,x in (('double_robustness-both_correct','both_correct'),('root_n_and_efficiency-n_2000','n_2000')):
        g=pd.concat([pd.read_parquet(B+k+'.parquet'),pd.read_parquet(B+'extension-'+k+'.parquet')]); S['pilot '+k]=g[g.cell==f'multinode_{C}__{x}'] if f'multinode_{C}__{x}' in set(g.cell) else g[g.name==f'multinode_{C}__{x}']
    S['FRESH n_2000']=d[d.cell==f'multinode_{C}__n_2000']
    T=[]; print('==',C)
    for k,g in S.items():
        e=g.estimate-g.truth; h=int(g.covered.sum()); n=len(g); T.append((h,n)); print(f'{k:42s}{n:6d} {h/n:.4f} [{cp(h,n)[0]:.4f},{cp(h,n)[1]:.4f}] bias/sd {e.mean()/e.std():+.3f} sd {e.std():.5f} se/sd {g.std_error.mean()/e.std():.3f}')
    A=np.array(T); fr=A[-1]; ot=A[:-1].sum(0); co=A[:3].sum(0); pi=A[3:-1].sum(0)
    for n,x in (('committed',co),('pilots',pi)): print('fresh against',n,round(x[0]/x[1],4),'Fisher p',fisher_exact([[fr[0],fr[1]-fr[0]],[x[0],x[1]-x[0]]])[1])
    for n,x in (('all but the pilots',co+fr),('all',ot+fr)): print(n,x,round(x[0]/x[1],4),cp(*x),'chance of the rung floor 742 of 800',binom.sf(741,800,x[0]/x[1]).round(3))
