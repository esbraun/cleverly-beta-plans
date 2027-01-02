"""Joint covariance and combined options on the unregistered extrap fixture."""
from routes import TMLE, _mar_data, _ix, _lr, np, patch, h, equal, dumps, loads
def run(case):
    d=_mar_data()
    i=np.arange(len(d))
    d["id"]=i//4
    d["S"]=i%2
    d["wt"]=np.where(i%13,1+i%5,0.)
    args=dict(treatment="A",delta="R",outcome="Y",covariates=["W"],weights="wt")
    if "cluster" in case:args["id"]="id"
    if "strata" in case:args.update(strata="S",covariates=["W","S"])
    if "missing" in case:
        d["known"]=(i%19!=0).astype(int)
        d["A"]=d.A.where(d.known==1)
        args["treatment_delta"]="known"
    repeat="repeat" in case
    keys=("ey1","ey0","ate","rr","or")
    def fit():
        return TMLE(outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),
            cross_fit=repeat,n_folds=5,repeats=3 if repeat else 1,simultaneous=False,
            random_state=71,estimands=keys).fit(d,**args).single()
    f=fit()
    saved=loads(dumps(f))
    with patch.object(h,"_mar_mode",return_value="off"):
        old=fit()
    equal(f.covariance(keys),saved.covariance(keys))
    if not repeat:equal(f.covariance(keys)-old.covariance(keys),np.diag([f[k]._added-old[k]._added for k in keys]))
    for name,e in f.estimates.items():
        equal(f.covariance([name])[0,0],e.variance+e._added)
        assert e.psi==old[name].psi
        equal(e.ci,saved[name].ci)
    for split in f.repeats:
        rebuilt,_=f.estimator.retarget(f.data,split.nuisance,estimands=f.config.estimands)
        for name,e in split.estimates.items():
            equal(e._mar.gross,rebuilt[name]._mar.gross)
    for suffix in (["","[S=0]","[S=1]"] if "strata" in case else [""]):
        for kind in ("rr","or"):
            new=f.ratio("ey1"+suffix,"ey0"+suffix,kind=kind)
            equal(new.ci,saved.ratio("ey1"+suffix,"ey0"+suffix,kind=kind).ci)
            if not repeat:assert new._mar is not None
    print(case,len(f.estimates),len(f.repeats),"PASS",flush=True)
for case in ["weighted","weighted cluster","weighted strata","weighted cluster missing","weighted cluster repeat","weighted strata repeat"]:
    run(case)
