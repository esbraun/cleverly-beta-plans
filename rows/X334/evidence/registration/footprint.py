"""Line-indexed inventory of replaced definitions and sites, from base."""
from pathlib import Path
import re
out=[]
slugs=['correlated-contrast-interval','hazard-time-varying-multinode','mtp-policy-variance']
ids=[s.replace('-','_') for s in slugs]
for p in sorted(Path('../base/tests/studies').glob('*.py')):
 if any(i in p.name for i in ids) or p.name in ('x334_fits.py','x334_gates.py','x334_driver.py'):
    for i,line in enumerate(p.read_text(encoding='utf8').splitlines(),1):
        if re.match(r'^(?:def |class |[A-Z_]+.* = |    (?:resampling_seed|modules|seed|property_cells)=)',line):
            out.append(f'{p.relative_to("../base").as_posix()}:{i} {line.strip()[:95]}')
for id in ids:
 for file in ('regenerate.py','manifest.json','run.log'):
    p=Path('../base/tests/canonical')/id/file
    if not p.exists():continue
    for i,line in enumerate(p.read_text(encoding='utf8').splitlines(),1):
        if (file=='regenerate.py' and i==1) or re.search('^commit: |"(seed|resampling_seed|cleverly_commit)":',line):
            out.append(f'{p.relative_to("../base").as_posix()}:{i} {line.strip()[:75]}')
for file in ['tests/canonical/recorded-before.md','tests/canonical/provenance-revisions.md','tests/canonical/clause-bindings.csv','tests/canonical/asymmetric-audit-screen.csv','tests/canonical/interval-audit-screen.csv','tests/studies/evidence/band_rerun.py','tests/studies/evidence/asymmetric_audit.py','tests/unit/test_method_evidence.py','tests/unit/test_hazard_time_varying_multinode_study_design.py','tests/unit/test_mtp_policy_variance_registration.py','tests/unit/test_correlated_contrast_interval_design.py','docs/technical-reference/index.md','docs/technical-reference/inference.md',*['docs/technical-reference/method-evidence/'+name+'.md' for name in [*slugs,'index','validation-grid']]]:
 for i,line in enumerate((Path('../base')/file).read_text(encoding='utf8').splitlines(),1):
    m=re.search('|'.join(slugs+ids)+r'|PUBLISHED|needs a new run|^#|for cell in study.SIZES|DECLARED_GAPS|primary-gates|extra_artifacts|x334_gates|property_sample',line)
    if m and (not line.startswith('#') or any(s in file for s in slugs)):
        out.append(f'{file}:{i} {line[max(0,m.start()-20):m.end()+38].strip()}')
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',encoding='utf8',newline='\n')
print(len(out))
