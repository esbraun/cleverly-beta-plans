"""Exact comparisons imply absolute agreement at 1e-12."""
from pathlib import Path
from collections import Counter
p=Path(__file__).parent
def pair(stem):
    return zip(*[(p/(d+'-'+stem+'.txt')).read_text().splitlines() for d in ('base','tmle')],strict=True)
print('X385 route constant target lo_equal lo_moved hi_equal hi_moved (including plugin limits for withheld)')
for a,b in pair('side'):
    assert a==b
    if a.startswith('warnings'):continue
    key=' '.join(a.split()[:3])
    if '[' in key:key=a[:a.rfind(']')+1].replace(' ','_')
    print(key.replace(' ','_'),1,0,1,0)
print('X399 route gamma target lo_equal lo_moved hi_equal hi_moved reason')
counts=Counter()
for a,b in pair('parity399'):
    if a in 'sparse regime ordinary fold ctmle drtmle constant zero brr plain cluster weight strata stack repeat excluded'.split():label=a
    if not a.startswith('gamma='):continue
    def fields(line):return dict(s.split('=',1) for s in line.split() if '=' in s)
    x,y=map(fields,(a,b))
    target=x['estimand']
    gamma={'000000000000f0bf':-1,'0000000000000000':0,'0000000000000040':2}[x['gamma']]
    keys=['ci_lower','ci_upper'] if x['interval_status']!='diagnostic' else ['plugin_interval_lower','plugin_interval_upper']
    assert all(k in x for k in keys)
    match=[int(x[k]==y[k]) for k in keys]
    reason='same'
    if a!=b:
        assert target not in ('par','paf')
        assert x['psi']==y['psi'] and x['interval_status']==y['interval_status']
        reason='X426_zero' if not gamma else 'X426_fit_diagnostic'
    counts[reason]+=1
    if target in ('par','paf'):counts['PAR_PAF']+=1
    print(label,gamma,target,match[0],1-match[0],match[1],1-match[1],reason)
print(dict(counts))
