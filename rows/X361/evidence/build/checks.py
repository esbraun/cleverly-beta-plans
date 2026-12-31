"""Focused unregistered numerical witnesses, both worktrees."""
import numpy as np, warnings,sys
sys.argv[1:]=['checks']
from controls import M, np, f, DRTMLE, Means, Shares, LogisticRegression,fit,digest
from screen import reduced
from cleverly.estimators.serialize import loads,dumps
from cleverly.validation import correction_check,score_check
from cleverly.data import CausalData
from cleverly.sensitivity import truncation_curve
from cleverly import _support as S
warnings.simplefilter('ignore')
args=dict(outcome='Y',treatment='A',covariates=['V','W'])
def log():return LogisticRegression(C=np.inf,max_iter=2000)
for declared in (True,False):
 for case in ('ordinary','strata','clusters','weighted','missing'):
    frame=f.copy()
    opts=args.copy()
    opts['covariates']=['V','W','site']
    frame['site']=1.*(f.V>0)
    frame['cluster']=np.arange(len(f))%50
    frame['weight']=1.*(np.arange(len(f))%3!=0)
    if declared:opts.update(treatment_probabilities={0:'p0',1:'p1'})
    if case=='strata':opts.update(strata=['site'])
    if case=='clusters':opts.update(id='cluster')
    if case=='weighted':
        opts.update(weights='weight')
        if declared:opts.update(mechanism_law='target')
    if case=='missing':
        frame['delta']=1.*(np.arange(len(f))%4!=0)
        frame.loc[frame.delta==0,'Y']=np.nan
        opts.update(delta='delta')
    data=CausalData.from_frame(frame,**opts)
    def run(guard):
        s=DRTMLE(outcome_learner=log(),treatment_learner=log(),missingness_learner=log(),estimands=('ate',),random_state=0,simultaneous=False,n_bootstrap=4,max_outer=2,cross_fit=False,guard=guard,**reduced('s100'))
        r=loads(dumps(s.fit(data).single()))
        e=r.estimates['ate']
        replay=r.estimator.retarget(data,r.nuisance,estimands=('ate',),conditions=r.config.support_conditions)[0]['ate']
        same=r.estimator.refit(data)
        print(declared,case,guard,'labels',e.support.label,replay.support.label,same.estimates['ate'].support.label,'solved',r.solved_corrections,'warnings',[w.count for w in r.fit_warnings if 'Flexible reduced' in w.message], 'estimates',digest((e.psi,e.plugin_std_error,e.ci,e.influence_curve,score_check(r).rows,correction_check(r,tolerance=.0001).rows)),flush=True)
        assert e.psi==replay.psi==same.estimates['ate'].psi
    run(('Q','g'))
    if declared and case!='missing':run(())
