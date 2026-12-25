"""Identities: a coefficient's omitted curve from its cells, iterated-mean, SDR and hazard."""
import sys,warnings; warnings.simplefilter("ignore")
sys.argv=["x","/home/user/cleverly-tmle/src",".08","-.15",".8","3000","1"]
exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/exact.py").read().split("def one(s)")[0])
from cleverly.longitudinal import SDR
d=law(3000,np.random.default_rng(1)); d["w"]=np.random.default_rng(2).uniform(.5,1.5,3000)
def chk(f,tag):
    for m in f.repeats[0].msm_fits:
        L=np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design)); w=m.fits[0].obs_weights
        fit=m.model.fitted(m.projection.beta); D=0; psi=[f.scaler.unscale_levels(np.array([c.psi_scaled]))[0] for c in m.fits]
        for c,x in enumerate(m.fits): D=D+L[:,c,:]*(f.scaler.unscale_influence(x.influence_curve_scaled)+w*(psi[c]-fit[:,c]))[:,None]
        print(tag,m.cause,"max|curve - sum of loaded cell curves|",np.abs(D-m.influence_curves).max(),"scale",np.abs(m.influence_curves).max())
K=dict(treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]],weights="w")
for E in (LTMLE,SDR):
  for nf in (1,2):
    chk(E(P,reference=None,msm=MSM(design=X,terms=T,design_kind="known"),g_bounds=(.08,1.),n_folds=nf,outcome_learner=C(),pseudo_learner=R(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",**K),f"{E.__name__} folds {nf}")
g=np.random.default_rng(3); d["Y1"]=(g.random(3000)<.1).astype(int); d["Y2"]=np.maximum(d.Y1,d.Y)
d.loc[d.Y1==1,["L2"]]=np.nan; d.loc[d.Y1==1,["A2"]]=np.nan
X2=lambda l,h,w: np.column_stack([np.ones(len(w)),np.full(len(w),float(str(l)=="always")),np.full(len(w),float(h)),np.asarray(w.W,float)*(str(l)=="always")])
for lk in ("identity","logit"):
    chk(LTMLE(P,reference=None,survival_model="hazard",targeting="one_step",horizons=[1,2],msm=MSM(design=X2,terms=("1","a","h","aW"),link=lk,design_kind="known"),g_bounds=(.2,1.),n_folds=1,outcome_learner=C(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d.assign(A2=d.A2.fillna(0)) if 0 else d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],[]],weights="w"),"hazard "+lk)
