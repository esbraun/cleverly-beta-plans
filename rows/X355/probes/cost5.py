"""Real fits. cost5.py MODEL DRAWS: sound laws (every history possible, outcome model without the interaction). Uses the status, supplies_inference and the reported limits of each fit."""
import sys; import proto3 as z; import sound as so
from late import *
from concurrent.futures import ProcessPoolExecutor
def one(a):
    G,T,n,q,m,s=a; so.G=G
    o=dict(reference="late",horizons=[T],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False)
    o.update(dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    d=so.dr(T,n,s)
    try: r=LTMLE({"late":so.reg(T,q)},**o).fit(d,outcome=[f"Y{k}" for k in range(1,T+1)],treatment=[f"A{k}" for k in range(1,T+1)],baseline=["W"])
    except Exception as e: return str(G),T,n,str(q),m,np.nan,np.nan,np.nan,np.nan,np.nan,str(e)[:60]
    e=next(iter(r.estimates.values())); t=so.tr(T,q); _,_,_,U,B=z.read(r,d[["W"]].values)[0]; sh=e.supplies_inference; ci=e.ci if sh else (np.nan,)*2
    return str(G),T,n,str(q),m,U,B,(e.psi-t)/e.plugin_std_error,float(sh),float(ci[0]<=t<=ci[1]) if sh else np.nan,e.inference
if __name__=="__main__":
    m=sys.argv[1]; k=int(sys.argv[2])
    J=[(G,T,n,q,m,s) for G in ((0,.5,0),(-1,.5,2),(-1.5,1,3)) for T in (3,4,5) for n in (300,1000,4000) for q in ((.5,0),(.2,.6),(.9,0)) for s in range(k)]
    with ProcessPoolExecutor(int(sys.argv[3])) as e: R=pd.DataFrame(list(e.map(one,J,chunksize=4)),columns="G T n q m U B z shown cov inf".split())
    R.to_csv(f"cost5_{m}.csv")
    R["fl"]=R.B>=.5; R["new"]=(R.fl&(R.shown==1))*1.
    g=R.groupby(["G","T","n"]); a=g.agg(N=("z","count"),failed=("z",lambda x:x.isna().sum()),shown=("shown","mean"),flagged=("fl","mean"),new=("new","mean")); a["new_max"]=R.groupby(["G","T","n","q"]).new.mean().groupby(level=[0,1,2]).max()
    pd.set_option("display.width",200); print(m); print(a.round(2).to_string()); print("reported intervals, by flag: coverage, N"); print(R[R.shown==1].groupby(["G","T","fl"])["cov"].agg(["mean","count"]).round(3).to_string()); print(R[R.shown==1].groupby("fl")["cov"].agg(["mean","count"]).round(3).to_string())
