s=__import__("pathlib").Path(__file__).with_name("user_methods.py").read_text(); exec(s[:s.index("@dataclass(frozen=True)\nclass MyFun")])
class V(Ridge):
    def __init__(self,alpha=1.):
        if type(alpha) is str: raise ValueError("alpha must be a number")
        self.alpha=alpha
def un():
    v=V(); v.alpha="s"; e=TMLE(estimands=("ate",),outcome_learner=LinearRegression(),missingness_learner=v,**K); return ps(e.fit(f,outcome="Y",treatment="A",covariates=W).single())
go("unused learner whose clone raises ValueError",un)
def used():
    v=V(); v.alpha="s"; return ps(TMLE(estimands=("ate",),outcome_learner=v,**K).fit(f,outcome="Y",treatment="A",covariates=W).single())
go("used learner whose clone raises ValueError",used)
# replicate / known arrays: writable on main and wt?
def rep(route):
    def g():
        import tests.unit._capability_sweep_support as S
        d=S.KINDS["replicate_brr"].fit().data; return {k:getattr(d.replicates,k).flags.writeable for k in("multipliers","rscales","indicator")}
    return g
go("replicate arrays writable",rep(0))
def second():
    ol=Ridge(1.); s=CausalStudy(f,design=D()); m=MyMethod().with_overrides(outcome_learner=ol,**K); r=s.identify(ATE()).estimate(m); before=str(r.estimator.outcome_learner); ol.set_params(alpha=1e5); return before,"->",str(r.estimator.outcome_learner)
go("user method: learner on the result",second)
