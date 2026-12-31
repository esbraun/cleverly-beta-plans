from pathlib import Path
import cleverly
from tests.unit.test_study_provenance import _required,_recorded
from tests.studies.x334_fits import RECORDS
from tests.studies.evidence.manifest import study_module_hashes
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
lines=[]
for r in RECORDS.values():
 for version,modules in [('on disk',_recorded(r)),('declared',set(study_module_hashes(r)))]:
    lines.append(f'{r.slug} {version} missing {sorted(_required(r)-modules)}')
print(*lines,sep='\n')
Path(__file__).with_suffix('.txt').write_text('\n'.join(lines)+'\n',newline='\n')
