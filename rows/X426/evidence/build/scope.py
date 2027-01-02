"""Run after search.py > candidates. List unswept modules by name."""
from pathlib import Path
from runpy import run_path
tier=run_path('tmle/tests/tiers.py')['tier_of']
covered=set(Path(__file__).with_name("nearest.txt").read_text().splitlines())
covered.update('tests/unit/test_'+n+'.py' for n in ('policy_ratio_interval','hidden_variance_refits','hidden_flag','x424_design'))
for line in Path('candidates').read_text().splitlines():
    name=line.split()[0]
    if name not in covered and tier(Path(name))!='static':
        print('partial' if 'row_sweep' in name or 'plotting_result_matrix' in name else 'deferred',name)
