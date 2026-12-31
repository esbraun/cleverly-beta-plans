"""Run from tmle with its src and root on PYTHONPATH."""
from tests.studies.evidence.registry import registered
import re, json, time
from pathlib import Path
import pyarrow.parquet as pq
root=Path(__file__).resolve().parent
records=registered()
def write(name,rows):
    (root/name).write_text('\n'.join(rows)+'\n',newline='\n')
inv=[]
direct=[]
for s in records:
    if not s.artifacts.is_dir():print('absent directory',s.slug)
    sources={Path(f) for f in s.modules if f.endswith('.py')}|{Path(mod.replace('.','/')+'.py') for mod in (s.runner_module,s.properties_module)}
    hit=[]
    for f in sorted(sources):
        if f.is_file() and 'studies' in f.parts and re.search(r'cv_evaluation|fold_evaluation|targeting_scheme.{1,15}fold',f.read_text(encoding='utf8')):
            hit.append(f.stem)
    tables=[f for f in s.artifacts.iterdir() if f.suffix in ['.parquet','.gz','.jsonl'] or 'replicate' in f.name or f.name=='settle.csv']
    if hit or tables:
        print(s.slug,s.artifacts.name,s.n,','.join(hit)[:180],len(tables))
    if hit:direct.append(s.slug)
    inv.append(json.dumps([s.slug,s.artifacts.name,s.n,s.runner_module,hit,[f.name for f in tables],len(s.scenarios),list(s.property_cells)],default=list))
    for f in sorted(tables):
        if f.suffix=='.parquet':
            p=pq.ParquetFile(f)
            print(' ',f.name,p.metadata.num_rows,p.schema.names[:45])
print('total',len(records),len(direct))
write('inventory.txt',inv)
