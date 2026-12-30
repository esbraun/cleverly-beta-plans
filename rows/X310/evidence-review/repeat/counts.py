import json,random,sys
from pathlib import Path
p=Path('tests/canonical/two_fold')
c=json.loads((p/'blip-current-se.json').read_text())['cells']['blip:cs']
s=json.loads((Path(sys.argv[1])/'blip-present-se.json').read_text())['standard_errors']
import pyarrow.parquet as pq
sample=random.Random(3).sample(range(c['draws']),3)
f=pq.ParquetFile(p/'round-1/rows/blip-cs-fits.parquet')
v={i:[] for i in sample}
for b in f.iter_batches(4096,columns=['draw','stream','folds'],use_threads=False):
 for i,t,k in zip(*(x.to_pylist() for x in b.columns)):
  if i in v and t=='gated':v[i].append(k)
print(sample,[sorted(v[i]) for i in sample])
print(c['draws'],7*c['draws'],c['split_fits'],c['split_fits_over_10_medians'])
for k in ['2','5','10']:
 print(k,(s[k]['shown']+s[k]['withheld'])//5,c['draws']*(5 if k=='2' else 1))
