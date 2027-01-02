from pathlib import Path
import subprocess,re,difflib
root=Path('base')
for path,nums in {
'inference/node_variance':'107','tests/studies/default_band_properties':'197','tests/studies/band_t_reference_properties':'165',
'inference/_hidden':'164 222 234 251 485 519 526 558 571 573','inference/influence':'2401 2410 2419 2434 3050 3440 6386 6523 6567 6571 6600 6610','inference/results':'1121 1133 1764','estimators/iptw':'732 755 768 793 824 2058 2117 2119','estimators/tmle':'7634 7674 10643 12445 12733 12931 13287 13297 13311 13354 13385 13466 13948 13998','targets/base':'630 660 745','targets/builtin':'681 685 700 1243','estimators/ctmle':'2201','estimators/drtmle':'627','sensitivity/_tilt_targeting':'780 817','sensitivity/evalue':'1196 1239','tests/unit/test_policy_ratio_interval':'114 1023 1054 1121','tests/studies/policy_ratio_interval':'642 670 803 850','docs/technical-reference/inference.md':'190','docs/technical-reference/policy-ratio-interval.md':'60','docs/development/method-benchmarking.md':'680 712','docs/architecture-invariants.md':'33 1099','CLAUDE.md':'24 39'
}.items():
 p=path if path.endswith('.md') else ('' if path.startswith('tests') else 'src/cleverly/')+path+'.py'
 lines=(root/p).read_text().splitlines()
 old=subprocess.check_output(['git','-C','base','show','ab7b9df6:'+p],text=True).splitlines()
 mapping={a+i+1:b+i+1 for a,b,n in difflib.SequenceMatcher(None,old,lines,autojunk=False).get_matching_blocks() for i in range(n)}
 print(path, ' '.join(str(i) if mapping.get(i)==i else f'{i}->{mapping.get(i)}' for i in map(int,nums.split())))
