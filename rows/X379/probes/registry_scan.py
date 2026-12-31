from pathlib import Path
import json,csv
from tests.studies.evidence.registry import registered
root=Path('tmle')
records=registered()
print('registered',len(records))
hits={}
for r in records:
    d=r.artifacts
    manifest=d/'manifest.json'
    if not manifest.exists():
        print('missing manifest',r.slug)
        continue
    sources=json.loads(manifest.read_text(encoding='utf8')).get('study_module_sha256',{})
    for path in sources:
        if not path.startswith("tests/") or not path.endswith(".py"): continue
        f=root/path
        if not f.exists():
            print('missing source',r.slug,path)
            continue
        src=f.read_text(encoding='utf8')
        for term in ('ParametricMechanism','ParametricOutcome','_oat_stack','logistic_newton'):
            if term in src: hits.setdefault(term,set()).add(r.slug)
    if r.slug not in hits.get('ParametricMechanism',set()): continue
    print(r.slug,d.name)
    for kind in ['summary','properties','performance-tests']:
        with (d/(kind+'.csv')).open(encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        print(kind,len(rows),'counts',sorted(set(t['replicates'] for t in rows)),
              'failed',sorted(set(t.get('failed_replicates','') for t in rows)),
              'planned primary',r.replicates)
        if kind=='properties':
            print('drops',[(t['cell'],t['failed_replicates']) for t in rows if float(t['failed_replicates'] or 0)>0])
    print('absent',[p for p in ['property-replicates.parquet','replicates.parquet'] if not (d/p).exists()])
for k,v in hits.items(): print(k,len(v),sorted(v))

