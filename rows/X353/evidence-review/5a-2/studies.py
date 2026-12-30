from tests.studies.evidence.registry import registered
import csv,re
from pathlib import Path
check=Path('../plans/rows/X353/independent-review-5a-check.md').read_text(encoding='utf8')
seen={s:(int(a),int(b),int(c.replace(',',''))) for s,a,b,c in re.findall(r'\| `([^ `]+)` \| (\d+) of (\d+) \| ([\d,]+) \|',check)}
print(len(seen),sum(a<b for a,b,c in seen.values()),sum(b-a for a,b,c in seen.values()))
print('incomplete',[(s,a,b,c) for s,(a,b,c) in seen.items() if a<b])
regs=registered()
print(len(regs))
for r in regs:
 if r.slug not in seen and r.slug not in ('survival-ctmle','survival-dr-tmle','deep-ltmle-stack','thin-node-supplement'): continue
 def rows(file):
  p=r.artifacts/file
  if p.exists():
   with p.open(encoding='utf8') as f: yield from csv.DictReader(f)
 prim=[v for v in rows('performance-tests.csv') if v['implementation']==r.implementation and v['scenario'] not in set(r.reported_scenarios)|set(r.point_only_scenarios)]
 props={v['property'] for v in rows('properties.csv') if 'property' in v}
 print(r.slug,len(prim),r.replicates,','.join(sorted(props))[:140],r.runner_module.split('.')[-1],r.properties_module.split('.')[-1])

