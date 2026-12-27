from e import *
from cleverly.msm import MSM
import cleverly.longitudinal.hazard as HZ
g=np.random.default_rng(2); n=200; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w
c=panel(g,n,[np.where(f,0,.2)]); d=pd.DataFrame(dict(W=w,A=a,Y1=c[:,0]))
regs={"rule":rule,"ctl":0,"trt":1}; cells=list(regs)
def sat(l,h,fr): return np.column_stack([np.full(len(fr),float(str(l)==c)) for c in cells])
def trend(l,h,fr): return np.column_stack([np.ones(len(fr)),np.full(len(fr),{"ctl":0.,"rule":1.,"trt":2.}[str(l)])])
nm=sys.argv[1]; os.environ["X347"]="off"
for link in sys.argv[2:]:
    m=MSM(design=dict(sat=sat,trend=trend)[nm],terms=dict(sat=tuple(cells),trend=("1","a"))[nm],design_kind="known",link=link)
    t=time.time()
    try:
        r=LTMLE(regs,horizons=[1],simultaneous=False,random_state=0,n_folds=2,outcome_learner=LR(),treatment_learner=LR(),msm=m,survival_model="hazard",targeting="one_step",**({"step_size":.5} if nm=="sat" else {})).fit(d,outcome=["Y1"],treatment="A",baseline=["W"])
        print("==",nm,link,round(time.time()-t,1),"conv",[x.hazard.converged for x in getattr(r,"msm_fits",[]) or []]); show("",r)
    except Exception as e: print(nm,link,type(e).__name__,str(e)[:300])
    sys.stdout.flush()
