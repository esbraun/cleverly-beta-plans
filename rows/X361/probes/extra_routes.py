"""python extra_routes.py. Exercise additional front doors and established refusals."""
from repair_edges import DRTMLE, np, Path, warnings, reduced, flexible, compare, redirect_stdout
from tests.unit import test_known_treatment_mechanism as K, test_known_mechanism_weights as W
from tests.unit import test_replicate_weights as R
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.validation import score_check
from cleverly.estimators.serialize import loads,dumps

def report(key,r):
    e=r.estimates['ate']
    print(key,round(e.psi,9),round(e.plugin_std_error,8),e.inference,e.support.label,
          'scores',[(x.name,x.passed) for x in score_check(r).rows if not x.passed][:3],
          'active',r.extra['drtmle'].guard_in_force,flush=True)

def trial():
    f=K.law.point_frame(2)
    for form,x in K._forms(f,2).items():
        r=K._drtmle(**reduced('tree')).fit(f,**K.ROLES,treatment_probabilities=x).single()
        report(form,r)
        K._assert_truth(r,K.law.point_truth(2))
    for weight in ['covariates','treatment']:
        frame=W._frame(weight)
        r=W._fit(frame,'target',W._drtmle(**reduced('tree')))
        compare(r,W._fit(frame,'target',W._drtmle(guard=())))
        report(weight,r)
    f=K._finite_frame()
    design=K.PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'),treatment_probabilities=K._columns(2))
    effect=K.CausalStudy(f,design=design).identify(K.ATE())
    r=effect.estimate(K.DRTMLEMethod(**reduced('tree')).with_overrides(outcome_learner=K._wrong_outcome(),
             treatment_learner=K.NeverFit(),cross_fit=False,random_state=0))
    report('study',r)
    r=K._drtmle(**reduced('tree')).fit(f,**K.ROLES,treatment_probabilities=K._columns(2)).single()
    report('fit',r)
    print('initial declaration discrepancy',np.max(abs(r.nuisance.propensity.values-f[['p0','p1']].to_numpy())))
    for mode in ['iterative','one_step']:
        r=K._drtmle(**reduced('tree'),max_iter=1,tol=1e-14,step_bound=1e-6 if mode=='iterative' else None,targeting=mode,outcome_learner=LinearRegression()).fit(
             f,**K.ROLES,treatment_probabilities=K._columns(2)).single()
        report(mode,r)
        print('converged',r.fluctuations['mean'].converged)
    for label,kw in [('jackknife',dict(cluster_variance='jackknife')),('fold',dict(targeting_scheme='fold'))]:
        try: K._drtmle(**reduced('tree'),**kw)
        except Exception as ex: print(label,type(ex).__name__,str(ex)[:100])
    for role in ('outcome','treatment','residual'):
        kw=reduced('linear')
        kw[list(kw)[('outcome','treatment','residual').index(role)]]=None
        r=DRTMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,
                 random_state=0,estimands=('ate',),**kw).fit(f,**K.ROLES,treatment_probabilities=K._columns(2)).single()
        report('inherited '+role,r)
    frame,design=R._brr_frame(L=16,per=10)
    for known in (True,False):
        kw=dict(treatment_probabilities={0:'p0',1:'p1'},mechanism_law='target') if known else {}
        d=R._data(frame.assign(p1=.5,p0=.5),replicates=design,**kw)
        s=R._guarded()
        for key,z in reduced('tree').items(): setattr(s,key,z)
        r=R._fit(s,d)
        report('BRR '+str(known),r)
        print('df',r['ate'].reference_df,'interval',r['ate'].supplies_inference)
        s.replicate_variance='refit'
        try: R._fit(s,d)
        except Exception as ex: print('refit',type(ex).__name__,str(ex)[:90])
if __name__=='__main__':
    warnings.simplefilter('ignore')
    with Path(__file__).with_name('extra.txt').open('w',newline='\n') as h,redirect_stdout(h): trial()
