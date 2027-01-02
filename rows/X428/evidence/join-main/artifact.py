from tests.studies import x428 as m
import pandas as pd,hashlib,json
from pathlib import Path
p=Path('tests/canonical/x428')
a=json.loads((p/'manifest.json').read_text())
for f,v in a['artifacts'].items():assert hashlib.sha256((p/f).read_bytes()).hexdigest()==v
d=pd.read_parquet(p/'rows.parquet')
assert len(d)==2*sum(m.SIZES)
r=[]
for (j,k),g in d.groupby(['j','target']):
 assert len(g)==m.SIZES[j]
 r.append(m.verdict(j,k,g))
 if (j,k)==(6,'paf'):r.append(m.verdict(j,k,g,empty=True))
pd.testing.assert_frame_equal(pd.DataFrame(r),pd.read_csv(p/'verdicts.csv'),atol=1e-12,rtol=0)
print(len(d),'rows',len(r),'verdicts',all(x['clear'] for x in r))
