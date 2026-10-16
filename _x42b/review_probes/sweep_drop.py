import sys, time, os; sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x42b")
os.environ["CLF"]="poly"
from law import *
from concurrent.futures import ProcessPoolExecutor
N=10000; seeds=range(int(sys.argv[1]), int(sys.argv[1])+int(sys.argv[2]))
plans = P.regimens(P.LABELS, TAU)
def meth(q_bounds=None, outcome_learner=None):
    kw = dict(outcome_learner=outcome_learner or logit, pseudo_learner=LinearRegression(), treatment_learner=clf_poly(), ratio="classifier")
    t = Targeting(q_bounds=q_bounds) if q_bounds else Targeting()
    return TMLEMethod(models=ModelSpec(**kw), targeting=t, cross_fitting=CrossFitting(enabled=False), runtime=Runtime(random_state=1000, n_jobs=1))
def naive(f, with_L, label):
    cols = ["W1"] + ([f"L{t}" for t in range(1,TAU+1)] if with_L else []) + [f"A{t}" for t in range(1,TAU+1)]
    X = f[cols].copy(); m = LogisticRegression(max_iter=2000, C=1e6).fit(X, f["Y"])
    Xd = X.copy()
    for t in range(1,TAU+1): Xd[f"A{t}"] = P.MAPS[label](X[f"A{t}"].to_numpy(), f[f"L{t}"].to_numpy())
    return float(np.mean(m.predict_proba(Xd)[:,1]-m.predict_proba(X)[:,1]))
def one(seed):
    import threadpoolctl, warnings; threadpoolctl.threadpool_limits(1)
    t0=time.time(); f = sample_c(N, seed, cens=False); row={"seed":seed}
    with warnings.catch_warnings(record=True) as W:
        warnings.simplefilter("always")
        r = CausalStudy(f, design=design(cens=False)).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=meth())
        rr = CausalStudy(f, design=design(cens=False, outcome="R")).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=meth(q_bounds=(0.0,10.0), outcome_learner=LinearRegression()))
    row["warn"]=";".join(sorted({w.category.__name__ for w in W}))
    row["t"]=time.time()-t0
    sup = r.diagnostics.support().to_frame()
    for lab in ("price_up","price_down"):
        k=f"ate_regimen[{lab} vs natural_prices]"
        for nm,res,tr in (("y",r,P.truth(3,f"ate[{lab}]")),("r",rr,P.truth(3,f"er[{lab}]")-P.truth(3,"er[natural_prices]"))):
            e=res[k]; row[f"{nm}_{lab}_psi"]=e.psi; row[f"{nm}_{lab}_se"]=e.std_error; row[f"{nm}_{lab}_cov"]=int(e.ci[0]<=tr<=e.ci[1]); row[f"{nm}_{lab}_lo"]=e.ci[0]; row[f"{nm}_{lab}_hi"]=e.ci[1]; row[f"{nm}_{lab}_truth"]=tr
        row[f"adjL_{lab}"]=naive(f,True,lab); row[f"omitL_{lab}"]=naive(f,False,lab)
        s3 = sup[(sup.regimen==lab)&(sup.time==3)].iloc[0]
        row[f"maxw_{lab}"]=float(s3.max_weight); row[f"essr_{lab}"]=float(s3.effective_n/s3.n_followed)
    row["label"]=r["ate_regimen[price_up vs natural_prices]"].support.label+"/"+rr["ate_regimen[price_up vs natural_prices]"].support.label
    return row
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: rows=list(ex.map(one, seeds))
    df=pd.DataFrame(rows); df.to_csv(sys.argv[3], index=False)
    print(df.describe().T.round(4).to_string())
