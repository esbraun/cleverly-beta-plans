import csv
from collections import Counter
from pathlib import Path
from tests.studies.evidence.red_cells import package_floor
for study in ['designs','msm']:
    p=Path('tests/canonical')/('few_cluster_longitudinal_'+study)/'point-floors.csv'
    a=list(csv.DictReader(p.open()))
    stats=Counter((int(x['floor']),package_floor(x['package_family'],x['kind'],x['design'])) for x in a)
    print(study,len(a),stats)
    for x in a:
        key=x["package_family"],x["kind"],x["design"]
        floor=package_floor(*key)
        if floor<40:print(key,x["floor"],floor)
