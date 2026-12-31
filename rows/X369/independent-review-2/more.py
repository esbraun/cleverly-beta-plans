from tests.unit.test_cluster_jackknife_fitted import *
from cleverly._support import without_policy_tie, with_policy_tie, with_width, RegressionWidth, Support
from dataclasses import asdict, replace
warnings.simplefilter("ignore")
for case in ["competing","repeated","held","first"]:
    f=fitted_frame(100)
    cols=dict(FITTED_COLUMNS)
    opt=dict(outcome_learner=LogisticRegression(), q_bounds=None, restricted_horizons=[2])
    spec={"p":(1,(2,0,1,1,0)),"a":(0,0)}
    if case=="competing":
        cols.update(outcome={"r":["R1","R2"],"d":["D1","D2"]})
        opt.update(competing_learner=LogisticRegression())
    if case=="repeated":
        cols.update(outcome=Repeated(["Y1","Y"]))
        opt={}
    if case=="held":
        cols.update(outcome=["E1","E2"],treatment="A2")
        spec={"p":((2,0,1,1,0),),"a":(0,)}
    if case=="first":
        cols.update(outcome=["E1","E2"])
        spec={"p":((1,0,1,1,0),1),"a":(0,0)}
    if case in ("competing","first"): f=f.assign(A2=f.A2.where(f.E1==0))
    r=fitted_policy_fit(scripted_regimens(spec),frame=f,columns=cols,reference="a",cluster_variance="influence_curve",**opt)
    d=r.repeats[0]
    for z in [r,d,estimator_module._refit_bound(r,d,r.config.g_bounds)]:
        count=0
        for n,x in z.estimates.items():
            for item in (x,*(x.components or ())):
                m=item.name
                relevant=case in ("first","held") or ("t=2" in m and not m.startswith(("rmst","rmtl")))
                want=relevant and "fold average" in m and item.supplies_inference
                if item.support.reason.count(POLICY_TIE)!=int(want): print("mismatch",case,m,want,item.support.reason.count(POLICY_TIE))
                count+=want
                if POLICY_TIE not in item.support.reason: assert asdict(without_policy_tie(item.support))==asdict(item.support)
        print(case,len(z.estimates),count)
base=Support("experimental","Something else.")
ratio=RegressionWidth("outcome","p",None,1,1,False,10,5.,"rows",.2,False,None,False,"Use fewer columns.")
for record in [base,replace(base,row_record=base)]:
    s=with_width(record,[ratio],"mean","point")
    assert asdict(without_policy_tie(s))==asdict(s)
    assert asdict(without_policy_tie(with_policy_tie(s)))==asdict(s)
print("width passed")
