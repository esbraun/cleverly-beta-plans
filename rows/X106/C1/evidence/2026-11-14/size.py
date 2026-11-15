"""Size the 1k nonregression pair count from the pilot pairs (X106 plan 2.2 rule)."""
import json, math, sys
from statistics import mean, stdev
from scipy import stats
rows=[json.loads(l) for l in open('results.jsonl')]
p=[r for r in rows if r['n']==1000 and r.get('phase', 'pilot') == 'pilot'][:10]
b=[r['final'] for r in p if r['arm']=='baseline']; c=[r['final'] for r in p if r['arm']=='candidate']
for name,key,lim in (("wall","wall",1.10),("incremental rss","incremental_rss",1.05)):
    x=[math.log(cc[key]/bb[key]) for bb,cc in zip(b,c)]
    s=stdev(x); df=len(x)-1
    s80=s*math.sqrt(df/stats.chi2.ppf(0.20,df)); obs=mean(x)
    need=next((n for n in range(7,31) if stats.t.ppf(0.975,n-1)*s80/math.sqrt(n) <= (math.log(lim)-obs)/2), None)
    print(name,'pilot ratio',round(math.exp(obs),4),'sd',round(s,4),'s80',round(s80,4),'n',need if need else 'REVISE (>30)')
