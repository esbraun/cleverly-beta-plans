from pathlib import Path
from collections import Counter
import gzip,csv,re,json
c=Counter()
for f in Path('tmle/tests/studies').rglob('*'):
    if f.suffix not in ('.csv','.gz','.parquet','.jsonl'): continue
    c[f.suffix]+=1
    if f.suffix=='.parquet':
        import pyarrow.parquet as pq
        cols=pq.read_schema(f).names
    elif f.suffix=='.jsonl':
        with f.open() as h: cols=list(json.loads(h.readline()))
    else:
        op=gzip.open if f.suffix=='.gz' else open
        with op(f,'rt',encoding='utf-8-sig') as h: cols=next(csv.reader(h),[])
    if any(re.fullmatch(r'(?:selection_|outer_|validation_)?fold(?:_id|_label)?',k,re.I) for k in cols):
        print(f.name,cols[:14])
print(c)
