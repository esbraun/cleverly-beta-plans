"""Preserve exact sections. Compare X385 changes separately."""
import json
from collections import Counter
def read(name):
 return dict(map(json.loads,open(name+'.jsonl')))
a,b,c=map(read,['base','tmle','joined'])
assert a.keys()==b.keys() and len(b)==653
counts=Counter()
for key,row in b.items():
 for field in row.keys()|a[key].keys():
  if row.get(field)==a[key].get(field): continue
  print(key,field)
  counts[field]+=1
  assert field in ('export/ate_regimen[rule vs never]','to_frame')
  assert key in c and row==c[key]
print(len(a), 'cases,',sum('refusal' in v for v in b.values()),'refusals, merge differences',counts,'unexplained 0')
