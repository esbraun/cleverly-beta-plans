from pathlib import Path
from tests.tiers import tier_of
import re,subprocess
names=subprocess.check_output(['git','ls-files','tests/**/test*.py',':!tests/canonical/**'],text=True).splitlines()
groups={'static':[],'near':[],'other':[],'omitted_static':[]}
for name in sorted(names):
 p=Path(name)
 s=p.read_text()
 if tier_of(p)=='static':
    skip=p.stem in {'test_canonical_line_endings','test_canonical_runner_parity','test_study_seed_roots'}
    groups['omitted_static' if skip else 'static'].append(name)
 elif re.search(r'\b(?:ArmMean|natural_course_mean|_with_arm_components|observed_variance|_PolicyInterval|attributable|_reach|_qualifying_cuts|_ratio_inputs|_risk_moves|_moved_means|_ratio_reach|paf|PAF|TMLE|CTMLE|DRTMLE|AdaptiveIPTW|_assemble)\b',s) or re.search('memory_guard|hidden|policy_ratio|interval_check|plotting_core|x424',name):
    groups['other'].append(name)
for k,items in groups.items():
 Path('../'+k+'.txt').write_text(''.join(x+'\n' for x in items))
 print(k,len(items))
