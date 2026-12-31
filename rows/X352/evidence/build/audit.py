"""Run from the library root with its source first."""
import csv, re
from pathlib import Path
import cleverly
from tests.studies.evidence.registry import registered
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
out = Path(__file__).parent
with (out/'cells.csv').open('w', newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['study','family','cell','role','replicates','coverage','se_ratio'])
    for r in registered():
        if r.slug.startswith('few-cluster'): continue
        for name in ('properties','summary'):
            p=r.artifacts/(name+'.csv')
            if not p.exists(): continue
            for x in csv.DictReader(p.open(encoding='utf-8')):
                family=x.get('property','truth')
                cell=x.get('cell') or x.get('scenario','')+'/'+x.get('estimand','')
                if re.search(r'(^|[^a-z])(par|paf|attributable|nie|iie)([^a-z]|$)',cell.lower()) or 'mediation-incremental' in r.slug or ('mediation' in r.slug and re.search('indirect',cell)):
                    writer.writerow([r.slug,family,cell,x.get('role'),x.get('replicates'),x.get('coverage'),x.get('se_ratio')])
                    if family=='truth' and r.slug=='missingness-tilt-inference': print(cell)
        for scenario,keys in r.scenarios.items():
            ratios=[k for k in keys if re.search(r'(^|[^a-z])(rr|or|ratio|par|paf)([^a-z]|$)',k.lower())]
            if ratios: print(r.slug,scenario,ratios)
