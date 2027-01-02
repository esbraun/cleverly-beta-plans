"""Record file boundaries for the bounded route run without executing tests."""
from pathlib import Path
import pytest
from collections import Counter
class Inventory:
    def pytest_collection_finish(self,session):
        counts=Counter(item.nodeid.split('::')[0] for item in session.items)
        total=0
        for p,n in counts.items():
            total+=n
            print('boundary',total,n,p,flush=True)
root=Path(__file__).parent
files=(root/'selected.txt').read_text().splitlines()
skip=['--deselect='+s for s in (root/'exclusions.txt').read_text().splitlines()]
raise SystemExit(pytest.main(['--collect-only','-qq',*files,*skip],plugins=[Inventory()]))
