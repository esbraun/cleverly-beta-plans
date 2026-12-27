# later covariates: cross-fitted (n_folds=2) and in-sample; sibling equality, and what status an excluded target has when a free later node is empty; policy/static/stochastic limit statuses
import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
W=np.where
nf=int(sys.argv[1])
def mk(regs,ref,hz,**k): return LTMLE(regs,reference=ref,horizons=list(hz),simultaneous=False,random_state=0,n_folds=nf,outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=LinearRegression(),survival_model="hazard",targeting="one_step",step_size=.01,**k)
def data(s,h1,h2):
    g=np.random.default_rng(s); n=800; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w; L=(g.random(n)<.5).astype(float)
    c=panel(g,n,[W(f,h1,.2),W(f,h2,.2)])
    d=pd.DataFrame(dict(W=w,A=a,L=L,Y1=(c[:,0]>0).astype(int),Y2=(c[:,1]>0).astype(int))); d.loc[d.Y1==1,"L"]=np.nan; return d
fit=lambda d,regs,hz,**k: mk(regs,"rule",hz,**k).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L"]])
def pr(tag,r):
    for k,v in r.fits.items(): print(tag,k,repr(float(v.psi_scaled)),"const",v.hazard_constant_nodes,"barred",v.hazard_barred,"conv",v.hazard.converged)
    for k,e in r.estimates.items(): print("    ",k,e.inference)
os.environ["X347"]="drop"
d=data(0,0,.15)
for hz in ([1,2],[2]): pr(f"excl hz{hz}",fit(d,{"rule":rule},hz,node_bounds={1:(.002,.5)}))
d=data(0,0,0)
pr("excl, node2 free and empty",fit(d,{"rule":rule},[1,2],node_bounds={1:(.002,.5)}))
pr("limit0 both",fit(d,{"rule":rule},[1,2]))
d=data(0,.2,1.)
pr("limit1 at node 2",fit(d,{"rule":rule},[1,2]))
