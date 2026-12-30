from screen import shipped,configurations,S,D,pd
from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as F
import csv,gzip,collections
f=shipped()
print(next(iter(F)))
def named(d):
 k,l,c,y=d.nodes,d.levels,d.censoring,d.outcome
 return f"k{k}_l{'c' if l=='continuous' else l}_{c}_{y}"
allkeys={(a,named(b),c):v for (a,b,c),v in F.items() if not c.startswith('msm')}
assert allkeys=={(r.family,r.design,r.kind):r.ship for r in f.itertuples()}
print(len(f),f[f.ship<40].design.nunique(),f[f.ship<40].kind.value_counts().to_dict())
configs={tuple(t[1:]) for t in configurations()}
need=set(); gated=set(); stats=collections.Counter(); bykey=set()
for r in csv.DictReader(gzip.open(D/'pilot-gates.csv.gz','rt')):
 fit,d,size,j=r['fit'],r['design'],r['sizes'],int(r['clusters'])
 if r['gated']!='True':continue
 kind=next(x.kind for x in S.estimands(d) if x.name==r['estimand'])
 k=S.family_of(fit),d,kind
 if j<allkeys[k]:continue
 bykey.add(k);need.add((fit,d,size,j))
 gated.add(f"{fit}-{d}-{r['estimand']}__{size}__j{j}")
 stats['shared' if kind.startswith(('rule','stochastic')) else 'static']+=1
print('keys',len(bykey),'screen',len(configs),'need',len(need),'missing',len(need-configs),'extra',len(configs-need),stats)
n=len(gated)
stats.clear()
for r in csv.DictReader(open(D/'properties.csv')):
 if r['role']!='control':continue
 c=r['cell'].rsplit('__',1)[0]
 if c not in gated:continue
 gated.remove(c)
 stats[r['gated_decision']]+=1
 stats['lost']+=int(int(r['decision_lost'])>0)
 stats['heavy']+=int(r['heavy']=='True')
 stats['withheld']+=int(int(r['withheld_draws'])>0)
 stats['near']+=int(float(r['se_ratio_bound'])>1.18)
print('controls',n,len(gated),stats)
print(n*.0005,n*.36373265)
for (a,b,c),v in F.items():
 if named(b)=='k1_l2_none_end':print(a,c,v)
