"""Name candidate files beyond the static tier and the targeted pytest invocations."""
from pathlib import Path
import re
from tests.tiers import tier_of
folder=Path(__file__).parent
script=(folder/'checks.sh').read_text()
names=set()
for batch in re.findall(r'tests/unit/test_\{([^}]+)\}.py',script):
    names.update('tests/unit/test_'+k+'.py' for k in batch.split(','))
files={line.split()[0] for line in (folder/'candidates.txt').read_text().splitlines()}
static={p for p in files if tier_of(Path(p))=='static'}
for label,paths in [('static_hits',static),('selected',names),('deferred',files-static-names)]:
    (folder/(label+'.txt')).write_text(''.join(p+'\n' for p in sorted(paths)))
    print(label,len(paths))
