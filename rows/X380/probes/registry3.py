"""Conservative screen of the registry, declarations, recorded paths and committed summary cells."""
from pathlib import Path
import csv,re
from functools import cache
from tests.studies.evidence.registry import registered
root=Path.cwd()/'tmle'
prior={line.split('|')[1].strip(' `') for line in
       (root/'tests/canonical/recorded-before.md').read_text(encoding='utf8').splitlines()
       if 'X319' in line and line.startswith('|')}
source=re.compile(r'\b(?:msm\s*=|MSM\(|ConditionalContrast\(|BlipProjection\(|assess_score\(|HazardMSM\(|RegimenMSM\(|projection_basis\s*=)')
term=re.compile(r'msm|projection|blip|calibration_slope|score_assessment',re.I)
@cache
def declares(module):
    p=root/module
    return p.is_file() and source.search(p.read_text(encoding='utf8')) is not None
def table(p):
    if not p.is_file():return
    with p.open(encoding='utf8') as f:
        for r in csv.DictReader(f):
            yield r.get('cell','') or r.get('scenario','')
studies=registered()
count=0
for s in studies:
    base=s.artifacts
    mods=set([m.replace('.','/')+'.py' for m in (s.runner_module,s.properties_module)])
    direct=any(declares(m) for m in mods)
    indirect=any(declares(m) for m in s.modules if m.startswith('tests/studies/') and m.endswith('.py'))
    n=z=0
    for file in ('summary.csv','properties.csv'):
        for cell in table(base/file):
            n+=1
            z+=int(bool(term.search(cell)))
    if direct or indirect or z or base.name in prior or term.search(s.slug):
        print(s.slug,int(base.name in prior),int(direct),int(indirect),z,n,
              'raw' if any(base.glob('*replicates*.parquet')) else '-')
        count+=1
print('flagged',count,'of',len(studies))
