import numpy as np, pandas as pd
from scipy.special import ndtr, ndtri, roots_hermitenorm
from pathlib import Path
from tests.studies import projection_methods as study, repeated_sizing as rs, projection_methods_pilot as pilot
d=Path('tmle/tests/studies')
p=pd.read_csv(d/'projection_methods_rerun.csv').set_index(['group','term'])
s=pd.read_csv(d/study.THREE/'summary.csv')
c=pd.read_csv(d/study.THREE/'correlations.csv')
m=study.STUDY.margins
z=ndtri(.995)
x,w=roots_hermitenorm(80)
w/=sum(w)
prob={}
for term in study.TERMS:
    r=p.loc['dr_glm_4k',term]
    a=r.se_ratio+x*r.se_ratio_se
    sd=.74*a/np.sqrt(17600)
    prob['glm '+term]=w@(ndtr((a-1.07)/sd-z) if term!='W1' else ndtr((1.2-a)/sd)-ndtr((.8-a)/sd))
    for group in ['dr_known_4k','dr_both_4k','dr_glm_4k']:
        r=p.loc[group,term]
        b=r.standardized_bias+x*r.standardized_bias_se
        v=w@rs.bias_equivalent_probability(m,abs(b),2400)
        if group!='dr_glm_4k': prob[group+term]=v
        else: print('extra bias at 2400',term,v)
    l,h=[p.loc['dr_slow_'+i+'k',term] for i in ['4','64']]
    a,b=l.standardized_bias,h.standardized_bias
    sd=np.sqrt((2+(a*a+b*b)/2)/1000)
    full=np.linalg.norm([sd,l.standardized_bias_se,h.standardized_bias_se])
    prob['growth '+term]=ndtr((abs(b)-abs(a)-z*sd)/full)
    print(term,abs(b)-abs(a),sd,full)
    for row in [l,h]:
        se=np.sqrt((1+row.standardized_bias**2/2)/1000)
        print('rung fail risk',ndtr((.25+z*se-abs(row.standardized_bias))/np.hypot(se,row.standardized_bias_se)))
for label in ['dr_known_4k',study.THREE]:
    if label==study.THREE:
        ratios=dict(zip(s.cell,s.se_ratio))
        n=int(s.replicates.min())
    else:
        ratios={study.calibration_cell(study.GROUP_BY_LABEL[label],t):p.loc[label,t].se_ratio for t in study.TERMS}
        n=int(p.loc[label].draws.min())
    def corr(names):
        assert len(names)==1
        return np.eye(len(names))
    groups=rs.calibration_groups(ratios,n,corr)
    bound=rs.heterogeneity_bound(groups)
    print(label,groups,bound)
    for size in range(5600,17601,400):
        val=rs.calibration_family_pass_probability(m,size,groups,bound)
        if val>=.90: break
    print(size,val)
    prob[label]=val
print('actual sizing',pilot.three_size(s,c))
print('no pairs',pilot.three_size(s,c.iloc[:0]))
print('mutated',pilot.three_size(s.assign(coverage=0,covered=0,se_ratio_se=.5),c))
for k,v in prob.items(): print(k,float(v))
print('bound',1-sum(1-v for v in prob.values()),'product',np.prod(list(prob.values())))
for vals,errors in [(p.loc['dr_known_4k'].se_ratio,p.loc['dr_known_4k'].se_ratio_se),(s.se_ratio,s.se_ratio_se)]:
    for sigma in [np.repeat(1/np.sqrt(19998),len(vals)),errors]:
        results=[w@rs.calibration_pass(m,5600,r+e*x) for r,e in zip(vals,sigma)]
        print('arm averages',results,np.prod(results),1-sum(1-v for v in results))
q=pd.read_parquet(d/'projection_methods_probes.parquet')
print(q.columns)
print(q.query("version=='one_pass'").groupby(['mode','term']).size())
print('pilot V',s.se_ratio[1]+np.array([-1,1])*z*s.se_ratio_se[1])
