from cleverly._support import registered_rows
from cleverly._support_rows import POINT_RATIOS
from read import pd,p
d=pd.read_csv(p/'audit.csv')
print('RR summary match studies and totals',len(d[(d.committed_summary_rows+d.property_matches)>0]),
      d.committed_summary_rows.sum(),d.property_matches.sum())
print('point ratio table')
for k,v in POINT_RATIOS.items():
    if 'rr' in v.kinds:
        print(k,v.study,v.cell)
print('declared ratios')
for r in registered_rows():
    for t in r.targets or ():
        if t.statistic in ('risk_ratio','odds_ratio','survival_ratio'):
            print(r.id,t.statistic,t.interval,t.regimens,t.visits)
print('weak law')
from compare import evaluate, show
for method in ('full','select','one','two','three','oracle3'):
    show(method,*evaluate('weak',method))
for k in ['trial_15','trial_15b','rare','rare_r','low']:
    x,n=evaluate(k,'three')
    print(k,x.groupby(['label','on'])[['new','hit']].agg(['sum','size']))
from scipy.stats import binomtest
both=pd.concat([evaluate(k,"three")[0] for k in ("trial_15","trial_15b")])
s=both[both.sup]
print(binomtest(int(s.hit.sum()),len(s)).proportion_ci(.99))
