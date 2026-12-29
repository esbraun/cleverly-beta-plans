from tests.studies.evidence.registry import registered
from pathlib import Path
import json,re
rows=Path('plans/rows/X345/studies.md').read_text().splitlines()[18:]
classes={s:i for i,row in enumerate(rows) for s in re.findall(r'`([^`]+)`',row)}
out={}
for r in registered():
 k=r.artifacts.name
 out[k]=dict(slug=r.slug,kind=classes.get(r.slug,-1),module=r.runner_module,props=r.properties_module,sizes={s:[r.n_of(s),r.replicates_of(r.implementation,s)] for s in r.scenarios})
Path('scratch/reg.json').write_text(json.dumps(out,indent=1),newline='\n')
print(len(out))
