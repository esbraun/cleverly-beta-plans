"""Run against the pinned editable checkout with -B; prints joined, deterministic records."""
import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path

import cleverly
from cleverly._support import registered_rows

random.seed(712)
root = Path(cleverly.__file__).resolve().parents[2]
sys.path.insert(0, str(root))


def plain(x):
    if isinstance(x,type):
        return x.__name__
    if hasattr(x,"__dataclass_fields__"):
        return {k:plain(getattr(x,k)) for k in x.__dataclass_fields__}
    if hasattr(x,"items"):
        return {k:plain(v) for k,v in x.items()}
    if isinstance(x,(set,frozenset)):
        return [plain(v) for v in sorted(x)]
    if isinstance(x,(tuple,list)):
        return [plain(v) for v in x]
    return x

def records(path, cols):
    if not path.exists():
        return []
    with path.open(encoding='utf-8-sig', newline='') as f:
        return [{k:r[k] for k in cols if r.get(k)} for r in csv.DictReader(f)
                if r.get("implementation","cleverly") in (subject, "cleverly")]

rows = registered_rows()
refs = {s for r in rows for s in r.evidence}
reg = {}
for m in (root/'tests/canonical').glob('*/manifest.json'):
    meta = json.loads(m.read_text(encoding='utf8'))
    if meta.get("slug") in refs:
        reg[meta["slug"]] = m
out = Path(__file__).resolve().parents[2] / 'runs/D'
out.mkdir(parents=True, exist_ok=True)
print("Expected 459 unique rows, observed",len(rows),len({r.id for r in rows}),"studies",len(refs),"expected no unmatched slugs",sorted(refs-reg.keys()),flush=True)
grid = {}
for slug in sorted(refs & reg.keys()):
    path = reg[slug].parent
    manifest = path/'manifest.json'
    meta = json.loads(manifest.read_text(encoding='utf8'))
    config = meta.get('configuration',{}).copy()
    sources = [f for f in meta.get("study_module_sha256",{}) if "evidence/" not in f]
    subject = meta.get("generated_with",{}).get("subject",{}).get("implementation","cleverly")
    for key in ['seed','resampling_seed','margins','failure_bound','scenario_seed_owners']:
        config.pop(key, None)
    primary = records(path/'summary.csv', ('scenario','estimand','n','replicates'))
    props = records(path/'properties.csv', ('property','cell','role','n','rate_sizes','replicates','passed'))
    grid[slug] = dict(folder=path.relative_to(root).as_posix(), sources=sources,
                      declared_n=config.get("n"), config=config, primary=primary, props=props)
    if not props and not primary:
        print("custom",slug, sorted(p.name for p in path.glob('*.csv')))
for name, table in [('rows',{r.id:r for r in rows}),('studies',grid)]:
    with (out/f'grid_{name}.jsonl').open('w',encoding='utf8',newline='\n') as f:
        for key, val in table.items():
            print(json.dumps([key,plain(val)],sort_keys=True,separators=(',',':')), file=f)
print("Observed primary/property rows", sum(len(s['primary']) for s in grid.values()),sum(len(s['props']) for s in grid.values()))
print("Key footprints",Counter((r.key.kind,r.key.engine[0]) for r in rows))
print("Options",Counter(k for r in rows for k,v in r.key.options))
