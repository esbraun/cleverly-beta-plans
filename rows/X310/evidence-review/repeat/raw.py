from pathlib import Path
import json,pyarrow.parquet as pq,pyarrow.compute as pc
from collections import Counter
for i in (1,2):
 p=Path('tests/canonical/two_fold')/f'round-{i}'
 d=json.loads((p/'reading.json').read_text())
 for name,c in d['cells'].items():
  t=Counter()
  r=Counter()
  for b in pq.ParquetFile(p/'rows'/(name.replace(':','-')+'-fits.parquet')).iter_batches(8192,use_threads=False):
   b=b.filter(pc.equal(b['stream'],'gated'))
   for k,n,f,x in zip(*(b[field].to_pylist() for field in ('folds','realized','error','repeats'))):
    t[k]+=1
    if f:r[str(f)[:105]]+=1
    else: assert n==k and x==1
  print(i,name,t,sum(r.values()),r if name in ('sdr:ad','ltmle:ad') else '')
  assert dict(t)=={int(k):v*(5 if k=='2' else 1) for k,v in c['draws'].items()}
  assert sum(r.values())==c['failed_fits']
