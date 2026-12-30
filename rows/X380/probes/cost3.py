"""Planning estimate across both X54 timing files, capped at the declared number."""
from pathlib import Path
import time,csv,random
from collections import Counter
import guard as G
from oracle import M,D,law
from tests.studies.few_cluster_longitudinal_looks import stream_of
from cleverly.exceptions import CleverlyError
G.install()
rates={}
for suffix in ('','2'):
    path=Path(__file__).resolve().parents[2]/'X54/diag'/('l3-rerun'+suffix)/'timing.csv'
    with path.open() as f:
        selected=0
        for r in csv.DictReader(f):
            if float(r['share'])>0:
                key=r['design'],r['sizes'],int(r['clusters']),r['fit']
                rates[key]=float(r['cpu_seconds'])/int(r['replicates'])
                selected+=1
    print('file',suffix,selected,'cumulative',len(rates),flush=True)
rng=random.Random(380)
smoke=rng.sample(sorted(rates),96)
tot=0
count=Counter()
start=time.process_time()
for key in smoke:
    d,z,j,f=key
    spec=law.DESIGNS_BY_NAME[d]
    tot+=rates[key]
    i=0
    try:
        seed=D.draw_seed(d,z,j,i,stream_of(key[:3]),M.SEED)
        frame=law.draw(spec,j,D.STEP_LAWS.get(z,z),seed,latent='step' if z in D.STEP_LAWS else 'scaled')
        M.fit_rows(f,spec,z,j,i,frame,requested=8000)
        count['fit']+=1
    except (CleverlyError,ValueError,RuntimeError) as exc:
        count[type(exc).__name__]+=1
cpu=time.process_time()-start
print(count,'pilot',tot,'smoke',cpu,'ratio',cpu/tot)
cost=Counter()
for k,v in rates.items():
    cost[k[:3]]+=v*8000/3600*cpu/tot
print(len(cost),'keys, CPU-hours at cap',sum(cost.values()),'largest key',max(cost.values()),
      'largest configuration',max(rates.values())*8000/3600*cpu/tot)
# Pack whole keys whenever possible. Expensive ones need separate configurations.
work=[]
for k,v in cost.items():
    if v<=5:work.append(v)
    else:work.extend(t*8000/3600*cpu/tot for a,t in rates.items() if a[:3]==k)
bins=[]
for t in sorted(work,reverse=True):
    for i,b in enumerate(bins):
        if b+t<=5:
            bins[i]+=t
            break
    else: bins.append(t)
print('over 5',sum(v>5 for v in cost.values()),'shards',len(bins),'largest',max(bins))
