from tests.studies.evidence.registry import registered
from pathlib import Path
import csv,re
regs=registered()
print(len(regs))
out=open('../scratch/gates.txt','w',encoding='utf8',newline='\n')
for r in regs:
 files=set(r.modules)|{r.runner_module.replace('.','/')+'.py',r.properties_module.replace('.','/')+'.py'}
 hits=[]
 for f in files:
  f=Path(f)
  if f.suffix=='.py' and 'evidence' not in f.parts and f.is_file() and re.search(r'\b(?:LTMLE|LongitudinalTMLE|ltmle|LTMLEFit|LTMLEEstimator)\b',f.read_text(encoding='utf8')):hits.append(f.stem)
 pr=r.artifacts/'performance-tests.csv'
 rows=list(csv.DictReader(pr.open(encoding='utf8'))) if pr.exists() else []
 if len(rows)>0 and not out.tell():print(list(rows[0]))
 active=[v for v in rows if v['scenario'] not in (r.reported_scenarios|r.point_only_scenarios) and v['implementation']==r.implementation]
 print('+' if hits else '-',r.slug,len(rows),len(active),r.publication_policy,','.join(r.property_cells),' '.join(sorted(hits)),file=out)
out.close()
print('done',len(Path('../scratch/gates.txt').read_text().splitlines()))
