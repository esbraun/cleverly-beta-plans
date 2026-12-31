"""Arguments: study, folder of the smoke run, output, keys that lose a fit. Fill a whole study with copies of trial fits (noise on the estimate) and one lost fit, then run the driver's own collect."""
import sys,json,time,resource,copy,random
from pathlib import Path
import pandas as pd
from tests.studies import x334_driver as D
slug,src,dst=sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3])
meta=D.identity(slug,False); random.seed(1); S=D.SHARDS[slug]
root=dst/slug
for j in range(S):
    (root/str(j)).mkdir(parents=True,exist_ok=True); (root/str(j)/'manifest.json').write_text(json.dumps(meta))
lost=sys.argv[4:]  # spec keys that lose replicate 5
for spec in D.cells(slug):
    base=[json.loads(l) for l in open(src/slug/'smoke'/(spec.key+'.jsonl'))]; base=[b['data'] for b in base if b['data']]
    fs=[open(root/str(j)/(spec.key+'.jsonl'),'w') for j in range(S)]
    for i in range(spec.count):
        if spec.key in lost and i==5: v=None
        else:
            v=copy.deepcopy(base[i%len(base)])
            for part in v:
                for r in part:
                    for k in ('replicate','rep'):
                        if k in r: r[k]=i
        fs[i%S].write(json.dumps(dict(rep=i,seed=spec.seed(i),seconds=1,data=v))+'\n')
    for f in fs: f.close()
    if spec.key in lost:
        pd.DataFrame([dict(implementation=D.RECORDS[slug].implementation,group_id=spec.key,scenarios=D.scenarios((spec,5)),replicates='5',attempt=1,**{'class':'exception'},stage='fit',call='',message='HeldCellError x',seed=str(spec.seed(5)))]).to_csv(root/str(5%S)/(spec.key+'-failures.csv'),index=False)
print('built',flush=True); t=time.time()
try: D.collect(root,slug)
except SystemExit as e: print('exit:',e)
print('collect seconds',round(time.time()-t),'peak GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
g=pd.read_csv(root/'gates.csv'); print(len(g),'gates',g.passed.value_counts(dropna=False).to_dict()); print(sorted(p.name for p in root.glob('*.*')))
