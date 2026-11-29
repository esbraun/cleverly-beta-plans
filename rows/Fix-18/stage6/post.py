import glob,sys,collections
import numpy as np
from scipy.optimize import minimize
from sklearn.isotonic import IsotonicRegression
def odds(p):
    p=np.clip(p,1e-9,1-1e-12); return p/(1-p)
def simplex(loss,k):
    res=minimize(loss,np.full(k,1/k),method="SLSQP",bounds=[(0,1)]*k,constraints=({"type":"eq","fun":lambda v:v.sum()-1},))
    v=np.clip(res.x,0,None); return v/v.sum()
def iso(s_obs,s_pol,folds=5,seed=0):
    # cross-fitted isotonic calibration of label on score, by unit folds
    n=len(s_obs); rng=np.random.default_rng(seed); f=rng.integers(0,folds,n)
    out_o=np.zeros(n); out_p=np.zeros(n)
    for k in range(folds):
        tr=f!=k; te=~tr
        m=IsotonicRegression(y_min=0,y_max=1,out_of_bounds="clip").fit(np.r_[s_obs[tr],s_pol[tr]],np.r_[np.zeros(tr.sum()),np.ones(tr.sum())])
        out_o[te]=m.predict(s_obs[te]); out_p[te]=m.predict(s_pol[te])
    return odds(np.clip(out_o,0,0.995)),odds(np.clip(out_p,0,0.995))
def rd(r,t): return (np.mean((r-t)**2), np.mean(r**2)/np.mean(t**2), r.max())
res=collections.defaultdict(list)
for f in sorted(glob.glob(sys.argv[1])):
    d=np.load(f); names=list(d["names"]); po,pp,t=d["p_obs"],d["p_pol"],d["truth"]; n=len(t)
    key=f.split("_")[-3]+"_"+f.split("_")[-2]
    y=np.r_[np.zeros(n),np.ones(n)]
    def ll(q): 
        q=np.clip(q,1e-9,1-1e-9); return -np.mean(y*np.log(q)+(1-y)*np.log(1-q))
    stacks={"dose":["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100"],
            "dose+gb":["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100","gb_d2","gb_d3"],
            "dose+gb+mle":["hist_gradient_boosting","random_forest","lasso","dso_c1","dso_c100","gb_d2","gb_d3","sieve_mle"],
            "lasso+dso+gb+mle":["lasso","dso_c1","dso_c100","gb_d2","gb_d3","sieve_mle"],
            "mle":["sieve_mle"],"gb_d3":["gb_d3"],"hgb":["hist_gradient_boosting"]}
    for s,mem in stacks.items():
        cols=[names.index(m) for m in mem]
        sub=np.vstack([po[:,cols],pp[:,cols]])
        w=simplex(lambda v: ll(sub@v),len(cols)) if len(cols)>1 else np.ones(1)
        so,sp=po[:,cols]@w,pp[:,cols]@w
        res[(key,s)].append(rd(odds(so),t)+(ll(np.r_[so,sp]),))
        ro,rp=iso(so,sp)
        res[(key,s+"+iso")].append(rd(ro,t)+(ll(np.r_[ro/(1+ro),rp/(1+rp)]),))
        # discrete
    cols=[names.index(m) for m in stacks["dose+gb+mle"]]
    risks=[ll(np.r_[po[:,c],pp[:,c]]) for c in cols]; b=cols[int(np.argmin(risks))]
    res[(key,"discrete(dose+gb+mle)")].append(rd(odds(po[:,b]),t)+(min(risks),))
    tp=t/(1+t); tq=d["truth_pol"]/(1+d["truth_pol"])
    res[(key,"oracle")].append((0,1,t.max(),ll(np.r_[tp,tq])))
for (key,s),v in sorted(res.items()):
    v=np.array(v); print(f"{key:8s} {s:26s} mse {np.median(v[:,0]):.3f} second med {np.median(v[:,1]):.3f} [{v[:,1].min():.2f},{v[:,1].max():.2f}] max {np.median(v[:,2]):5.1f} risk {v[:,3].mean():.4f}")
