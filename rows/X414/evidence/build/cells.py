"""Read the individual lines cited by the reviewed corrections, without opening draw files."""
import csv
from pathlib import Path
cases = {
'point_survival':[11,14,20,23,26], 'point_survival_crossfit':[6,9],
'learned_rule_cvtmle':[3,4], 'hazard_multinode':[54,55,56,57],
'drtmle_one_wrong':[2,3,21], 'longitudinal_mtp':[8], 'drtmle':[11,16,17],
'multi_arm_drtmle':[6,12,17,20,22], 'drtmle_stratified':[5,9,13,17,27],
'multi_arm_ctmle_selector':[4,7],'drtmle_mar_multi_arm':[12]}
truth={'point_survival_crossfit':range(11,19),'zepid_cvtmle':[2,3],'drtmle_composite':[15],
'drtmle_stratified':[10,19],
'ctmle_derivative':[3]}
for name,studies in [('properties',cases),('performance-tests',truth)]:
    for study,numbers in studies.items():
        file=Path('tests/canonical')/study/(name+'.csv')
        with file.open() as src:
            table=list(csv.DictReader(src))
        for n in numbers:
            item=table[n-2]
            print(file,n,*(k+'='+v for k,v in item.items() if v and (k in ['cell','role','property','scenario','implementation','estimand','coverage','passed','se_ratio'] or ('ci_' in k and k.startswith(('se_ratio','coverage','efficiency','reported_efficiency'))))))
