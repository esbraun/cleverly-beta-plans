"""python routes.py. Compare the current default and the zero-correction option.
Deliberately uses the existing guard=() path, with no patch to the library.
"""
from screen import M, DRTMLE, reduced, np, warnings, LinearRegression, LogisticRegression, Path
from cleverly.estimators.serialize import dumps, loads

def run(kind,guard):
    f,_=M.draw("two","continuous" if kind in ("units","base") else "binary",1000,np.random.default_rng([50100,1000]))
    if kind=="units": f.Y=10*f.Y+42
    if kind=="one": f.loc[f.A==1,"Y"]=1.
    f["block"]=np.arange(1000)//5
    f["weight"]=(np.arange(1000)%4!=0).astype(float)
    f["site"]=(f.V>0).astype(float)
    folds=kind in ("foldwise","pooled","repeats","cluster")
    args=dict(outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"})
    if kind=="cluster": args.update(id="block")
    if kind=="zero": args.update(weights="weight",mechanism_law="target")
    if kind=="strata": args.update(strata=["site"],covariates=["V","W","site"])
    continuous=kind in ("units","base")
    spec=DRTMLE(guard=guard,**reduced("tree"),cross_fit=folds,n_folds=5,
        reduced_crossfit="pooled" if kind=="pooled" else "foldwise",repeats=2 if kind=="repeats" else 1,
        estimands=("ey0","ey1","ate") if continuous else ("ey0","ey1","ate","rr","or"),
        outcome_learner=LinearRegression() if continuous else LogisticRegression(C=np.inf,max_iter=2000),
        g_bounds=(.01,.99),random_state=0,simultaneous=False)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r=spec.fit(f,**args).single()
        e=r.estimates["ate"]
        gap=e.psi-r.estimates["ey1"].psi+r.estimates["ey0"].psi
        line=[kind,"".join(guard) or "plain",e.psi,e.plugin_std_error,e.inference,e.support.label,"gap",gap]
        if kind=="saved":
            line.extend(["load",loads(dumps(r)).estimates["ate"].psi,
                         "refit",spec.refit(r.data).estimates["ate"].psi])
            for b in [(.01,.99),(.25,.75)]:
                try:
                    v=spec.retarget(r.data,r.nuisance,estimands=("ate",),g_bounds=b)[0]["ate"].psi
                    line.extend(["retarget",b,v])
                except Exception as err: line.extend(["retarget",b,type(err).__name__])
            line.extend([k+"="+str(r.estimates[k].psi) for k in ("rr","or")])
            line.extend(sorted({str(x.message)[:110] for x in w}))
        return " ".join(map(str,line))

if __name__=="__main__":
    with Path("routes.txt").open("w",newline="\n") as out:
        for kind in ("saved","base","units","one","zero","strata","foldwise","pooled","repeats","cluster"):
            for guard in ((),("Q","g")):
                try: line=run(kind,guard)
                except Exception as ex: line=f"{kind} {guard} {type(ex).__name__} {str(ex)[:140]}"
                print(line,flush=True)
                print(line,file=out,flush=True)
