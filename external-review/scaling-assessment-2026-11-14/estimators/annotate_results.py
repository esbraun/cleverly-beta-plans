"""Add configuration audit notes without altering raw child stdout or measurements."""
import json
from run_bounded import ROOT
path=ROOT/'results.jsonl';rows=[json.loads(s) for s in path.read_text().splitlines()]
for row in rows:
    case=row['case'];note={}
    if row.get('last_event',{}).get('event')=='budget_stop' or row.get('status')=='budget_stop':
        row['status']='budget_stop';row['scientific_call_attempted']=False;row.pop('configuration_audit',None);continue
    if case.startswith('point_iptw'):
        note.update(actual_outcome_side_learner='LinearRegression (the early generic GLM metadata label is incorrect)',actual_treatment_learner='LogisticRegression(max_iter=1000)',form='one_step' if case.endswith('onestep') else 'targeted')
    if case=='point_drtmle':note.update(reduced_outcome_learner='LinearRegression',reduced_treatment_learner='LogisticRegression(max_iter=1000)',reduced_mechanism_residual_learner='LinearRegression',reduced_crossfit='foldwise',guard='default nonempty guard')
    if case=='conditional':note.update(basis='Linear(W1), two terms',simultaneous=False)
    if case=='ep':note.update(sieve='fixed Linear(W1), two terms',default_sieve_cv=False,no_interval=True)
    if case=='atmle':note.update(form='cv',n_folds=3,actual_reported_parameters=1,default_working_basis=True)
    if case.startswith('continuous'):note.update(n_causes=1,n_arms=2,n_horizons=2,learner_folds=3,outer_folds=3,reported_parameters=8 if case!='continuous_preflight' else None,default_nuisance_libraries=True)
    if note:row['configuration_audit']=note
path.write_text(''.join(json.dumps(row)+'\n' for row in rows))
