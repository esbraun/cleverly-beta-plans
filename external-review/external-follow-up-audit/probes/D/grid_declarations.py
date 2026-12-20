"""Review literal declarations and locate parameter expressions without importing any study runner."""
import ast
import csv
import json
from pathlib import Path
import sys

root = Path(sys.argv[1])
out = Path(__file__).resolve().parents[2]/'runs/D'
studies=dict(map(json.loads,(out/'grid_studies.jsonl').read_text(encoding='utf8').splitlines()))
docs={}
for source in sorted(set(f for v in studies.values() for f in v["sources"] if f.endswith(".py"))):
    content=(root/source).read_text(encoding='utf8')
    if 'StudyRecord(' not in content:
        continue
    tree=ast.parse(content)
    constants={getattr((n.targets[0] if isinstance(n,ast.Assign) else n.target),'id',None):n.value.value
               for n in tree.body if isinstance(n,(ast.Assign,ast.AnnAssign)) and isinstance(n.value,ast.Constant)}
    for a in ast.walk(tree):
        if not isinstance(a, ast.Call) or not getattr(a.func,'id','')=='StudyRecord':
            continue
        kw={k.arg:k.value for k in a.keywords}
        slug=getattr(kw.get('slug'),'value',None)
        if slug is None and isinstance(kw.get('slug'),ast.Name):
            slug=constants.get(kw['slug'].id)
        if slug in studies:
            docs[slug]=[f'{source}:{a.lineno}']+[ast.unparse(kw[k]) if k in kw else '' for k in ('n','scenario_n','replicates','scenarios','property_cells','runner_module','properties_module')]
print('Expect 157 slug matches. Literal declarations',len(docs),'unmatched',sorted(studies.keys()-docs.keys()))
with (out/'grid_declarations.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['slug','record','n','scenario_n','replicates','scenarios','property_cells','runner_module','properties_module'])
    for slug in sorted(studies):
        writer.writerow([slug]+docs.get(slug, ['see manifest sources']))
