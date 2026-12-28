import sys, late
from late import *
from concurrent.futures import ProcessPoolExecutor
late.LATE=-.6
def draw_c(n,seed,start=0.):
    d=draw(n,seed,start); r=np.random.default_rng(10**6+seed); op=np.ones(n,bool)
    for k in range(1,T+1):
        # dropout at 5 percent, before the event
        a=d[f"A{k}"].notna().values&op; c=np.where(r.random(n)<.05,0.,1.)
        d[f"C{k}"]=np.where(a,c,np.nan); lost=a&(c==0)
        d.loc[lost|~op,f"Y{k}"]=np.nan if True else 0
        op=a&(c==1)&(d[f"Y{k}"].values==0)
        for j in range(k+1,T+1): d.loc[~op,[f"A{j}"]]=np.nan
        gone=~op
        if k<T:
            ev=(d[f"Y{k}"].values==1)
            d.loc[ev,f"Y{k+1}"]=1.
            keep=ev
        prev_gone=gone
    # rows whose event happened keep NaN after the event
    ev=np.zeros(n,bool)
    for k in range(1,T+1):
        d.loc[ev,f"Y{k}"]=np.nan
        ev|=(d[f"Y{k}"].values==1)
    return d
def fitc(d,reg,model="hazard",**kw):
    o=dict(reference="never",horizons=[1,2,3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1)
    if model=="hazard": o.update(survival_model="hazard",targeting="iterative")
    else: o.update(pseudo_learner=LinearRegression(),simultaneous=False)
    o.update(kw)
    return LTMLE({"late":reg,"never":0},**o).fit(d,outcome=[f"Y{k}" for k in range(1,T+1)],treatment=[f"A{k}" for k in range(1,T+1)],censoring=[f"C{k}" for k in range(1,T+1)],baseline=["W"])
P=(.5,.3,.8)
def one(a):
    s,m,st=a
    r=fitc(draw_c(2000,s,st),mk(*P),m)
    e=r.estimates["risk_regimen[late @ t=3]"]; lo,hi=e.ci if e.ci is not None else (np.nan,)*2
    return m,st,float(e.psi),float(e.plugin_std_error),float(lo),float(hi),e.inference,e.support.label,e.support.row
if __name__=="__main__":
    print("truth",truth(*P))
    with ProcessPoolExecutor(4) as ex_: R=pd.DataFrame(list(ex_.map(one,[(s,m,st) for m in ("hazard","iter") for st in (0.,.15) for s in range(int(sys.argv[1]))])),columns="m st psi se lo hi inf label row".split())
    t=truth(*P); R["cov"]=(R.lo<=t)&(R.hi>=t)
    print(R.groupby(["m","st"]).agg(psi=("psi","mean"),sd=("psi","std"),se=("se","mean"),cov=("cov","mean"),lab=("label","first"),row=("row","first"),inf=("inf","first")))
