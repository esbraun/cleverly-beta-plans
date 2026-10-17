import sys, time, json; sys.path.insert(0, sys.argv[1])
from law import *
from concurrent.futures import ProcessPoolExecutor
N=int(sys.argv[2]); seeds=range(int(sys.argv[3]), int(sys.argv[3])+int(sys.argv[4]))
plans = P.regimens(P.LABELS, TAU)
def naive(f, with_L, label):
    cc = f.dropna(subset=["Y"])
    cols = ["W1"] + ([f"L{t}" for t in range(1,TAU+1)] if with_L else []) + [f"A{t}" for t in range(1,TAU+1)]
    X = cc[cols].copy(); m = LogisticRegression(max_iter=2000, C=1e6).fit(X, cc["Y"])
    Xd = X.copy()
    for t in range(1,TAU+1): Xd[f"A{t}"] = P.MAPS[label](X[f"A{t}"].to_numpy(), cc[f"L{t}"].to_numpy())
    return float(np.mean(m.predict_proba(Xd)[:,1]-m.predict_proba(X)[:,1]))
def one(seed):
    import threadpoolctl; threadpoolctl.threadpool_limits(1)
    t0=time.time(); f = sample_c(N, seed)
    row={"seed":seed}
    r = CausalStudy(f, design=design()).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=method())
    row["t_y"]=time.time()-t0
    rr = CausalStudy(f, design=design(outcome="R")).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=method(q_bounds=(0.0,10.0), outcome_learner=LinearRegression()))
    row["t_all"]=time.time()-t0
    sup = r.diagnostics.support().to_frame()
    for lab in ("price_up","price_down"):
        k=f"ate_regimen[{lab} vs natural_prices]"
        for nm,res,tk in (("y",r,f"ate[{lab}]"),("r",rr,None)):
            e=res[k]; tr = P.truth(3, tk) if tk else P.truth(3,f"er[{lab}]")-P.truth(3,"er[natural_prices]")
            row[f"{nm}_{lab}_psi"]=e.psi; row[f"{nm}_{lab}_se"]=e.std_error; row[f"{nm}_{lab}_cov"]=int(e.ci[0]<=tr<=e.ci[1]); row[f"{nm}_{lab}_truth"]=tr
        row[f"adjL_{lab}"]=naive(f,True,lab); row[f"omitL_{lab}"]=naive(f,False,lab)
        s3 = sup[(sup.regimen==lab)&(sup.time==3)].iloc[0]
        row[f"maxw_{lab}"]=float(s3.max_weight); row[f"essr_{lab}"]=float(s3.effective_n/s3.n_followed)
    row["label"]=r["ate_regimen[price_up vs natural_prices]"].support.label
    return row
with ProcessPoolExecutor(int(sys.argv[5])) as ex:
    rows=list(ex.map(one, seeds))
df=pd.DataFrame(rows); df.to_csv(sys.argv[6], index=False)
print(df.describe().T.round(4).to_string())
