"""Aggregate studies.py counts. Run from tmle."""
import csv,json
from pathlib import Path
base=Path(__file__).resolve().parent
missing=[]
for line in (base/'inventory.txt').read_text().splitlines():
    slug,key,_,_,hit,tables,*other=json.loads(line)
    if not hit:continue
    if not tables:
        missing.append(slug)
        continue
    rows=list(csv.DictReader((base/f'{key}.csv').open()))
    for role in sorted(set(r['role'] for r in rows)):
        group=[r for r in rows if r['role']==role]
        flagged=sum(int(r['flagged']) for r in group)
        print(key,role,len(group),sum(int(r['rows']) for r in group),flagged)
        if key=='fold_evaluated_strata' and role in ['primary','positive']:
            weighted=[r for r in group if r['cell'].startswith(('weighted','binary_weighted'))]
            print('weighted still shown',sum(int(r['rows'])-int(r['flagged']) for r in weighted))
print(len(missing),'possible dependencies lacking tables')
print(', '.join(missing))
