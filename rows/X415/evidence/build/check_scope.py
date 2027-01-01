from pathlib import Path
import json
from tests import tiers, docs_impact, docs_map
path=Path('tests/unit/test_estimator_invariances.py')
print('Tier', tiers.tier_of(path))
print('Gating and listed pages',docs_impact.route([str(path)],docs_map.AREAS))
print('Unit cap',json.loads(Path('tests/ci-budget.json').read_text())['unit_seconds'])
