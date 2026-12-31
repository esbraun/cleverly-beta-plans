from schema import *
import numpy as np,warnings
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
plan={'equal10_arms','equal10_crd','equal10_share','unequal_arms','unequal_share'}
for path in (b,d):
    pilot=read(path,'pilot-clause-one')
    p=read(path,'properties','role cell passed clusters paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split())
    a=read(path,'property-failure-accounting')
    bad=set(a.loc[~a.gate_passed,'cell'])
    p=p[p.cell.str.contains('projection_log_ratio')].copy()
    p['family']=np.where(p.cell.str.contains('stacked'),'tmle_stacked','tmle_in_sample')
    p['law']=p.cell.str.split('__').str[1]
    for name,g in p.groupby('family'):
        c=g[g.role=='control']
        entry=9 if name=='tmle_in_sample' else 10
        a=pilot[(pilot.kind=='log_crr_projection')&(pilot.family==name)]
        assert not a[a.licensed].estimand.str.contains('W1').any()
        print(name,'pilot',a[a.law.isin(['unequal_arms','unequal_informative'])&~a.estimand.str.contains('W1')][['law','worst_ratio','licensed']].values)
        for label,laws in [('pilot',set(a[a.licensed].law)),('plan',plan)]:
            first=c.law.isin(laws)&~c.cell.str.contains('W1')&(c.paired_se_ratio_ci_upper>=.80)
            ctl=first|c.cell.isin(bad)|(c.paired_positive_se_ratio_ci_upper>1.2)|c.paired_se_ratio_ci_upper.isna()
            blockers=set(c[ctl].clusters)|set(g[(g.role=='positive')&~g.passed].clusters)
            print(label,'floor',min([j for j in g.clusters.unique() if j>max(blockers,default=0)]+[40]),'binding above entry',len(c[ctl&(c.clusters>=entry)]))
        print(c[(c.law=='unequal_arms')&~c.cell.str.contains('W1')].groupby('clusters').paired_se_ratio_ci_upper.agg(['min','max']).round(5))

