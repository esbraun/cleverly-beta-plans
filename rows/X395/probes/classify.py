"""Classify text hits conservatively. Preserve unknowns when individual rows are unavailable."""
import csv
from pathlib import Path
p=Path(__file__).parent
outside={'clustered-in-sample-tmle','few-cluster-point-estimands','in-sample-design-width-clusters',
         'longitudinal-repeated-crossfit','longitudinal-mtp','mediation-static',
         'continuous-survival-functionals','full-refit-bootstrap-and-derived-contrasts'}
with (p/'audit.csv').open(newline='') as f:
    d=list(csv.DictReader(f))
def hits(x):
    return int(x['committed_summary_rows'])+int(x['property_matches'])
unavailable=[x for x in d if hits(x) and x['slug'] not in outside and x['replicates']=='absent']
report=[]
for stem in ['tmle3','tmle3_cvtmle']:
    with (p/(stem+'.csv')).open(newline='') as f:
        r=list(csv.DictReader(f))
    assert len(r)==1600 and len({a['i'] for a in r})==len(r)
    report.append(f"{stem} {len(r)} rows, {sum(int(a['changed']) for a in r)} changes, maxima score, point, SE and endpoint differences")
    report.append(str([max(float(a[c]) for a in r) for c in ['ratio','point_gap','se_gap','old_endpoint_gap']]))
report.append(f'{len(outside)} excluded hits, {len(unavailable)} unavailable candidate studies')
for x in unavailable:
    report.append(x['slug']+' '+x['committed_summary_rows']+' '+x['property_matches'])
print('\n'.join(report))
(p/'classify.txt').write_bytes(('\n'.join(report)+'\n').encode())
