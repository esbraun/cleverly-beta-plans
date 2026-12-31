from pathlib import Path
import re,json,subprocess,time
from tests.studies.evidence.registry import registered
import pyarrow.parquet as pq
root=Path('tmle').resolve()
start=time.process_time()
records=registered()
print('registry',len(records))
files=subprocess.check_output(['git','-C','tmle','ls-files','-t','tests/canonical'],text=True).splitlines()
missing={s[2:] for s in files if s.startswith('S ')}
pattern=r'\b(?:MSM|BlipProjection|EffectModification)\s*[.(]|\b(?:msm|effect_modification)\s*='
for rec in records:
    d=rec.artifacts.resolve()
    meta=json.loads((d/'manifest.json').read_text(encoding='utf8'))
    names=re.findall(r'tests/(?:studies|canonical)/[^"]+?\.py"',json.dumps(meta))
    hit=[]
    for name in names:
        f=root/name[:-1]
        if f.is_file() and '/evidence/' not in name and re.search(pattern,f.read_text(encoding='utf8')):
            hit.append(f.stem)
    if not hit and d.name not in ['tmle3_msm','projection_methods','hazard_msm'] and not re.search('msm|blip|projection',str(rec.scenarios),re.I):continue
    absent=sum(s.startswith(d.relative_to(root).as_posix()+'/') for s in missing)
    print(d.name,absent,','.join(hit),flush=True)
    for f in d.glob('*.parquet'):
        table=pq.ParquetFile(f)
        print(f.name,table.metadata.num_rows,table.schema.names)
print('CPU',time.process_time()-start)
