from pathlib import Path
import csv
D=Path(__file__).parent
rows=list(csv.DictReader((D/'totals.csv').open()))
assert all(r['flags']=='0' for r in rows) and sum(int(r['attempts']) for r in rows)==2198157
out=[]
for r in sorted(rows,key=lambda r:r['slug']):
    k=r['study']
    code='F' if r['verification'] else 'FR'
    if k in 'categorical_incremental longitudinal_incremental_dropout longitudinal_repeated_crossfit option_stopping_point ovb_limit_plain projection_thin_cells replicate_thin_projections sequential_baselines_study learner_assessment_families learner_assessment_longitudinal learner_assessment_point learner_assessment_reassignment'.split():code+='P'
    if k in 'adaptive_tmle_selective working_model_few_events'.split():code+='D'
    ex=float(r['expected'])
    val=f'{ex:.3g}' if ex else '0m'
    out.append(f"|{r['slug']}|{r['P']}|{r['G']}|0|{val}|{code}|")
for k in ['mtp-pricing','mtp-tuning','mtp-tuning-extensions']:
    out.append(f'|{k}|0|0|?|?|FP|')
(D.parent.parent/'study-count.md').write_text((D/'text.md').read_text(encoding='utf8').replace('TABLEHERE','\n'.join(out)),encoding='utf8',newline='\n')
