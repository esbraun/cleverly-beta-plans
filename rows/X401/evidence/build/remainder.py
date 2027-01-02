from pathlib import Path
from tests.tiers import tier_of
import sys
folder=Path(sys.argv[1])
ran=set()
for name in ['first','second']:
    ran.update((folder/(name+'.txt')).read_text().splitlines())
ran.add('tests/unit/test_constant_level.py')
for line in (folder/'candidates.txt').read_text().splitlines():
    if line not in ran and tier_of(Path(line)) != 'static':
        print(line)
