import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
import numpy as np
from scipy.stats import norm
from cleverly.sensitivity import marginal_sensitivity_bounds, omitted_variable_bounds, robustness_value
which = sys.argv[1]
if which == "msm":
    from tests.studies import marginal_bound_coverage as s
    f,_ = s.draw_scenario("SH2", s.PRIMARY_N, 0); r = s.fit("SH2", f)
    for L in (.8,.9,.95,.99,.999):
        b = marginal_sensitivity_bounds(r, 1.5, level=L); print("msm", L, [x.limit_licensed for x in b.rows], b.summary().note_codes)
if which == "ovb":
    from tests.studies import ovb_limit_coverage as s
    for c, spec in s.CELLS.items():
        f,_ = s.draw_scenario(c, s.PRIMARY_N, 3); fit = s.fit(c, f)
        for lab in spec.parameters:
            r, name = s.parameter_result(c, fit, lab)
            out=[]
            for L in (.8,.9,.95,.975,.99,.999):
                b = omitted_variable_bounds(r, name, cf_y=.3, cf_d=.2, level=L); se=s.end_standard_errors(r,name,b); z=norm.ppf(L)
                out.append((L, b.limit_reading.licensed, round((b.lower-b.ci_lower)/se["lower"]-z,3) , round((b.ci_upper-b.upper)/se["upper"]-z,3)))
            strong = omitted_variable_bounds(r, name, cf_y=.9, cf_d=.9)
            print("ovb", c, name, r[name].support.label, r[name].interval_scale, out, "strong licensed:", strong.limit_reading.licensed, "rva", strong.robustness_value_ci, strong.rva_reading.licensed)
if which == "lr":
    from tests.studies import _learned_rule_ovb_limits_law as law
    f = law.draw("S1", law.N, 12345); fit = law.fit("S1", f, 7) if law.fit.__code__.co_argcount==3 else law.fit("S1", f)
    p = law.PARAMETERS["S1"][0]; r = law.result_of(fit,"S1",p)
    for L in (.8,.9,.95,.975,.99,.999):
        b = omitted_variable_bounds(r, p.name, cf_y=.3, cf_d=.2, level=L); print("lr", L, b.limit_reading.licensed)
if which == "ev":
    import inspect
    from cleverly.estimators import TMLE
    from tests.studies import evalue_limit_coverage as s, canonical_stratified_tmle as cst
    print([p for p in inspect.signature(TMLE.__init__).parameters if "alpha" in p or "level" in p])
    f,_ = s.draw_scenario("E3", 2000, 0)
    for a in (.2,.1,.05,.01):
        r = TMLE(outcome_learner=cst.logistic(), treatment_learner=cst.logistic(), cross_fit=False, estimands=("rr",), simultaneous=False, g_bounds=cst.G_BOUNDS, random_state=0, alpha_sig=a).fit(f, outcome="Y", treatment="A", covariates=list(cst.COVARIATES), strata=["V"]).single()
        e = r.sensitivity.evalue("rr[V=1]"); print("ev", a, e.level, e.limit_reading.licensed)
if which == "width":
    from cleverly.estimators import TMLE
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler
    g = np.random.default_rng(1); n = 4000
    import pandas as pd
    W = g.normal(size=(n,2)); A=(g.random(n)<1/(1+np.exp(-.3*W[:,0]))).astype(float); Y=(g.random(n)<1/(1+np.exp(-.4*A-.4*W[:,0]))).astype(float); D=(g.random(n)<.85).astype(float)
    V=(g.random(n)<.5).astype(int); 
    f=pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],A=A,Y=Y,D=D,V=V)); f.loc[f.D==0,"Y"]=np.nan
    lr=lambda: LogisticRegression(C=1e6,max_iter=3000)
    for deg in (2,7,15):
        q=make_pipeline(PolynomialFeatures(deg,include_bias=False),StandardScaler(),lr())
        r=TMLE(outcome_learner=q,treatment_learner=lr(),missingness_learner=lr(),cross_fit=False,simultaneous=False,estimands=("ate",),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W1","W2"],delta="D").single()
        b=omitted_variable_bounds(r,"ate"); print("width ovb",deg,r["ate"].support.label,"wide" , r["ate"].support.reason[:160].replace("\n"," "),"| limit licensed",b.limit_reading.licensed,b.summary().note_codes)
        h=f.assign(Y=Y)
        r=TMLE(outcome_learner=q,treatment_learner=lr(),cross_fit=False,simultaneous=False,estimands=("rr",),random_state=0).fit(h,outcome="Y",treatment="A",covariates=["W1","W2","V"],strata=["V"]).single()
        e=r.sensitivity.evalue("rr[V=1]"); print("width ev",deg,r["rr[V=1]"].support.label,"| limit licensed",e.limit_reading.licensed,e.summary().note_codes)
