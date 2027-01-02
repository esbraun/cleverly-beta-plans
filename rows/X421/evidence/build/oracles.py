"""Run with library and row probes on PYTHONPATH."""
from check import sample,fit,np,LogisticRegression
from cleverly.estimators.dose_response import DoseResponseTMLE,DoseResponse,make_estimate
from cleverly.data import CausalData
from cleverly.estimators.serialize import dumps,loads
from cleverly.exceptions import DataError,CapabilityError
from cleverly.plotting import curve
from tests.unit import test_dose_response_assessment as checks
import warnings
warnings.simplefilter('ignore')
for i in range(12):
    d,e=sample(i,500 if i<6 else 980)
    a,w=fit(d,None,.25,True)
    b,v=fit(e,None,.25,True)
    assert w==v and list(a.estimates)==list(b.estimates)
    assert [p.rows for p in a.pair_support]==[p.rows for p in b.pair_support]
    m=max(abs(p.kish-q.kish) for p,q in zip(a.pair_support,b.pair_support,strict=True))
    assert m<=.004
    gaps=[]
    for k,x in a.estimates.items():
        y=b.estimates[k]
        assert (x.inference,x.support.label)==(y.inference,y.support.label)
        n=len(e)
        ref=make_estimate(k,x.psi,np.r_[x.influence_curve*n/len(d),np.zeros(n-len(d))],
            n=n,cluster=None,scale="level",alpha=x.alpha,inference=x.inference,
            support=x.support,rule_widened=False,skew_interval=True)
        np.testing.assert_array_equal(y.influence_curve[len(d):],0)
        gaps.append([abs(y.psi-x.psi)/x.std_error,abs(y.std_error-ref.std_error)/x.std_error,
                     max(abs(np.subtract(y.ci,ref.ci)))/x.std_error])
    assert np.max(np.array(gaps)[:,:2])<=2e-5
    print(i,"point SE limits",np.max(gaps,axis=0),"Kish",m)
d,e=sample(45)
for reverse,scale in [(False,1),(True,1),(False,8)]:
    f=e.iloc[::-1].reset_index(drop=True) if reverse else e.copy()
    f.A*=scale
    learner=LogisticRegression(max_iter=1000)
    c=DoseResponse.spanning((scale,4*scale),3,fractions=(.25,))
    est=DoseResponseTMLE(c,outcome_learner=learner,treatment_learner=learner,cross_fit=False,random_state=172942119)
    fields=dict(outcome='Y',treatment='A',covariates=['W'],weights='wt')
    data=CausalData.from_frame(f,treatment_kind='continuous',**fields)
    z=est.fit(data)
    direct=est.fit(f,**fields)
    for key,x in z.estimates.items():
        assert x.influence_curve.tobytes()==direct.estimates[key].influence_curve.tobytes()
    rows=[s.rows for s in z.pair_support]
    if not reverse and scale==1:
        expected=rows
        checks.test_the_support_report_restates_the_pair_records(z)
        checks.test_every_sensitivity_row_refuses_with_its_record(z)
        z.validate()
        z.diagnostics.nuisance_models()
        try: z.diagnostics.refute()
        except CapabilityError: pass
        else: raise AssertionError
        assert curve(z).axes
        assert loads(dumps(z)).pair_support==z.pair_support
    assert rows==expected
    print("prepared, direct, reverse, scale",reverse,scale,rows)
from sklearn.linear_model import LinearRegression
est=DoseResponseTMLE(c,outcome_learner=LinearRegression(),treatment_learner=learner,cross_fit=False,random_state=172942119)
for kind,f in [('constant',e.assign(Y=1)),('empty stratum',e.assign(S=(e.wt==0).astype(int)))]:
    try:
        options={} if kind=='constant' else {'strata':['S'],'covariates':['W','S']}
        z=est.fit(f.assign(A=f.A*scale),**{**fields,**options})
        print(kind,"fit",list(z.estimates))
    except (DataError,CapabilityError) as err:
        print(kind,type(err).__name__,str(err)[:180])
