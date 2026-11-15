"""Add fixture dimensions from harness definitions; never change raw measurement values."""
import json,pathlib
root=pathlib.Path(__file__).resolve().parent
rows=[json.loads(line) for line in (root/'results.jsonl').read_text().splitlines()]
for r in rows:
 c=r['case'];n=r['n'];meta={'subjects':n,'fixture_seed':{'learners':0,'confounding':1,'targeting':3,'zipper':5}.get(c,721)}
 if c=='zipper':meta.update(subjects=40,replications=100,targets=3,n_argument='replications')
 elif c=='learners':meta.update(subjects=120,candidates=3,n_argument='fixture label; standalone diagnostics trains120rows')
 elif c=='bootstrap':meta.update(subjects=None,bootstrap_draws=1000,n_argument='saved bootstrap draws')
 elif c=='targeting':meta.update(subjects=300,half_samples=50,score_count=1,half_sample_seed=None if r.get('note') else 721)
 elif c=='confounding':meta.update(subjects=300,contour_grid=[26,26],covariates=4)
 elif c in ('influence','influence_clustered','forest'):meta.update(stored_curve='Student-t(df5)',targets=1,clusters=n//20 if c=='influence_clustered' else n)
 elif 'longitudinal' in c or c.startswith('weights'):meta.update(covariates_baseline=2,time_varying_covariates=1,nodes=2,regimens=2,horizons=2,folds=1,simultaneous_requested=('no_simultaneous' not in c))
 elif c=='curve_effect_ep':meta.update(covariates=2,modifiers=1,projection_terms=2,folds=3,display_grid=101,rug_limit=20000,producer_engine='EP fixed Linear sieve; GLM binomial / sklearn LogisticRegression',simultaneous_requested=None,pointwise_intervals=False)
 elif c.startswith('curve_effect'):meta.update(covariates=2,modifiers=1,projection_terms=2,folds=1,display_grid=101,rug_limit=20000,simultaneous_requested=('no_simultaneous' not in c))
 elif c=='auc_compare':meta.update(subjects=n,weights='positive nonuniform; additional small zero-weight guard fixtures')
 else:meta.update(covariates=2,targets=1,folds=2 if c=='repeats' else 1,repeats=2 if c=='repeats' else 1)
 r['fixture_dimensions']=meta
(root/'results.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print('Annotated',len(rows),'records from explicit harness fixture definitions')
