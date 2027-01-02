"""Candidate reads in registered summaries. Includes related controls, not unique fits."""
import csv,re
from tests.studies.evidence.registry import registered
patterns={
"tmle_mar":".","tmle_mar_arm_indexed_cvtmle":"^l[13]_",
"tmle_mar_attributable":"^attributable_","tmle_cde":".",
"composite_tmle_targets":".","drtmle_mar":".","drtmle_mar_multi_arm":".",
"drtmle_composite":".","drtmle_oat_per_arm_strata_missing":"missing|^n_|empirical_sd|reported_se",
"ctmle_derivative":"missing_outcome","drtmle_one_wrong":"^mar_",
"in_sample_design_width":"^missing_","default_bands":"^missing_outcome",
"small_sample_wald":"mar_multi_arm|^composite"}
# Use X426 build-2's broad property filters, then separate named arm risks.
from tests.studies import mar_hidden,x428,x433
reg=registered()
print('registered',len(reg))
for study in reg:
    d=study.artifacts
    rows=[]
    for tab in ('summary','properties'):
        file=d/(tab+'.csv')
        if not file.exists():continue
        with file.open() as f:
            for r in csv.DictReader(f):
                if tab=='summary':
                    s=r['scenario']
                    if not (r['implementation'].startswith('cleverly') and
                        re.search(r'(^|_)mar(_|$)|missing_outcome|three_arm_missing',s) and
                        'continuous' not in s and re.match(r'(guarded_|tmle_)?(ey[01]|ey\[)',r['estimand'])):continue
                    name=s+'/'+r['estimand']
                else:
                    name=r['cell']
                    if d.name not in patterns or not re.search(patterns[d.name],name):continue
                rows.append((tab,name,int(float(r['replicates']))))
    if rows:
        print(d.name,study.publication_policy,len(rows),sum(x[2] for x in rows),
              sum(x[0]=='summary' for x in rows),sum(bool(re.search(r'ey[01]|ey\[',x[1])) for x in rows))
        if study.publication_policy=='gated': print(' ',*[x[1] for x in rows])
print('X426',len(mar_hidden.cells)*len(mar_hidden.keys),mar_hidden.R)
for j in range(len(mar_hidden.cells)):
    print(j,[] if j in (5,6,7) else [k for k in mar_hidden.keys if k.startswith('ey')])
print('X428',len(x428.cells)*2,'PAR PAF only')
print('X433',7*len(x433.names),x433.R,x433.names)
