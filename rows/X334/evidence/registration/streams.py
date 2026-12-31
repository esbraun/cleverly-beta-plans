from pathlib import Path
import hashlib,json
import cleverly
from tests.studies import x334_driver as d
from tests.studies.evidence.seeds import replicate_seed
here=Path.cwd()
assert Path(cleverly.__file__).is_relative_to(here/'src')
lines=[str(Path(cleverly.__file__).relative_to(here).as_posix())]
for slug,r in d.RECORDS.items():
 specs=list(d.cells(slug))
 n=d.SHARDS[slug]
 cfg=json.loads((r.artifacts/'manifest.json').read_text())['configuration']
 if 'fit_sets' in cfg: assert cfg['fit_sets']==list(map(vars,specs))
 digest=hashlib.sha256()
 for s in specs:
  combined={}
  for j in range(n):
   for i in range(j,s.count,n):
    assert i not in combined
    combined[i]=d.seed((s,i))
  assert sorted(combined)==list(range(s.count))
  if here.name=='tmle' and s.family=='primary':
   for name in d.scenarios((s,0)).split(';'):
    assert all(replicate_seed(r,name,i)==combined[i] for i in combined)
  digest.update(json.dumps([vars(s),sorted(combined.items())]).encode())
 lines.append(f'{slug} {r.seed} {r.resampling_seed} {n} {len(specs)} {sum(s.count for s in specs)} {digest.hexdigest()}')
out='\n'.join(lines)+'\n'
print(out)
Path(__file__).with_name(here.name+'-streams.txt').write_text(out,newline='\n')
