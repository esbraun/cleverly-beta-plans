"""Size the C2c 32k thread pairs from the 5-pair pilot (plan 2.2 rule): lower 95% bound of one-thread over four-thread wall >= 2.0."""
import json, math, sys
from statistics import mean, stdev
from scipy import stats
PHASE=sys.argv[1]; T=float(sys.argv[2]) if len(sys.argv)>2 else None
rows=[json.loads(l) for l in open('results.jsonl')]
p=[r for r in rows if r['phase']==PHASE]
a=[r['final'] for r in p if r['mode']=='plain']; b=[r['final'] for r in p if r['mode']=='n-jobs=4']
print('hashes equal', len({f['hash'] for f in a+b})==1, 'statuses', {f['status'] for f in a+b})
x=[math.log(u['wall']/v['wall']) for u,v in zip(a,b)]
print('walls 1t',[round(u['wall']) for u in a],'4t',[round(v['wall']) for v in b])
s=stdev(x); df=len(x)-1; s80=s*math.sqrt(df/stats.chi2.ppf(0.20,df)); obs=mean(x)
need=next((k for k in range(7,31) if obs-stats.t.ppf(0.975,k-1)*s80/math.sqrt(k)>=math.log(T if T else 1.25)),None)
print('ratio',round(math.exp(obs),4),'sd',round(s,4),'lower95 (pilot n=5)',round(math.exp(obs-stats.t.ppf(0.975,df)*s/math.sqrt(5)),4),'pairs',need or 'REVISE (>30)')
print({k:[f.get(k) for f in a] for k in ('incremental_rss',)}, {k:[f.get(k) for f in b] for k in ('incremental_rss',)})
