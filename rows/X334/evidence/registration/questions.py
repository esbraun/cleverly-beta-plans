"""Show the unresolved registration contracts. Run in tmle on the registration worktree."""
import json
from pathlib import Path
import cleverly
from tests.unit.test_support_rows import ALL_ROWS,EXEMPT_STUDIES
from tests.studies.x334_fits import RECORDS
from tests.unit.test_study_provenance import _required,_recorded
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
p=RECORDS['mtp-policy-variance']
m=json.loads(p.artifact('manifest.json').read_text())
c=m['configuration']
out=[str(set(RECORDS)-{s for row in ALL_ROWS for s in row.evidence}-set(EXEMPT_STUDIES)),
     'committed vs declared '+str(((c['seed'],c['resampling_seed']),(p.seed,p.resampling_seed))),
     'missing artifacts '+str(sorted(set(p.property_artifacts)-m['sha256'].keys())),
     'missing hashes on disk '+str(sorted(_required(p)-_recorded(p))),
     'missing from declared modules '+str(sorted(_required(p)-set(p.modules)))]
print(*out,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(out)+'\n',newline='\n')
