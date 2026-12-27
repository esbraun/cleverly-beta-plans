from e import *
from cleverly.msm import MSM
os.environ["X347"]="off"
regs={"rule":rule,"ctl":0}
def ref(l,h,fr): return np.column_stack([np.ones(len(fr)),np.full(len(fr),float(str(l)=="rule"))])
g=np.random.default_rng(2); n=200; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
c=panel(g,n,[np.where(f,0,.2)]); d=pd.DataFrame(dict(W=w,A=a,Y1=c[:,0]))
for hz in (True,False):
    kw=dict(survival_model="hazard",targeting="one_step",step_size=.5) if hz else dict(pseudo_learner=LinearRegression())
    try:
        r=LTMLE(regs,horizons=[1],simultaneous=False,random_state=0,n_folds=2,outcome_learner=LR(),treatment_learner=LR(),msm=MSM(design=ref,terms=("1","rule"),design_kind="known",link="identity"),**kw).fit(d,outcome=["Y1"],treatment="A",baseline=["W"])
        print("hazard" if hz else "iter",[x.hazard.converged for x in r.msm_fits if x.hazard]); show("",r)
    except Exception as e: print("hazard" if hz else "iter",type(e).__name__,str(e)[:300])
