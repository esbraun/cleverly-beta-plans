import proto
from repro import *
import cleverly.longitudinal as L
from cleverly.interventions import Incremental,Stochastic
from cleverly.estimators.serialize import dumps,loads
from cleverly.msm import MSM
from time import process_time
warnings.filterwarnings("ignore")
d=law(408008)
dw=d.assign(cl=np.arange(len(d))%50,wt=1.)
i=dw.index[(dw.W==dw.A)&(dw.E1==0)][0]
dw.loc[i,["P2","Q2","E2","wt"]]=0
ds=d.assign(A=(d.A==d.W).astype(int))
one={"rule":1,"ctl":0}
o={c:[c+"1",c+"2"] for c in "PQ"}
def repl(refit):
    from cleverly.learners import GLM
    z=d.assign(wt=1.)
    for j in range(10): z["jk"+str(j)]=np.where(np.arange(len(d))%10==j,0.,10/9)
    des=cleverly.ReplicateDesign(columns=tuple("jk"+str(j) for j in range(10)),type="JK1")
    data=L.LongitudinalData.from_frame(z,replicates=des,weights="wt",treatment="A",baseline=["W"],outcome=o)
    return LTMLE(REG,reference="ctl",horizons=[1,2],n_folds=1,random_state=408004,outcome_learner=GLM(family="binomial"),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(random_state=408003),competing_learner=LogisticRegression(random_state=408015),replicate_variance=refit).fit(data)
sat=MSM(design=lambda p,h,x:np.column_stack([np.full(len(x),float(p=="ctl")),np.full(len(x),float(p!="ctl"))]),terms=("ctl","risk"),design_kind="known")
def ipsi():
    z=law(408009,q=(.2,1.))
    z["B"]=np.random.default_rng(408010).integers(2,size=len(d)).astype(float)
    z.loc[z.E1==1,"B"]=np.nan
    return IPSI({"rule":Incremental(2.),"ctl":Incremental(1.)},reference="ctl",horizons=[1,2],n_folds=1,random_state=408004,outcome_learner=T2().set_params(random_state=408002),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(random_state=408003)).fit(z,outcome=o,treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
cases={
 "ordinary":lambda:seeded(d),
 "hazard":lambda:seeded(d,"hazard"),
 "folds":lambda:seeded(d,n_folds=5),
 "repeats":lambda:seeded(d,n_folds=5,repeats=3),
 "clusterzero":lambda:seeded(dw,id="cl",weights="wt"),
 "survivor":lambda:seeded(dw),
 "save":lambda:loads(dumps(seeded(d))),
 "stored":lambda:seeded(d,restricted_horizons=(3,)),
 "static":lambda:seeded(ds,"hazard",regimens=one),
 "policy":lambda:seeded(d,variance="policy_weighted",simultaneous=False),
 "sdr":lambda:seeded(d,"x",cls=SDR),
 "isotonic":lambda:seeded(d,isotonic=True),
 "msm":lambda:seeded(d,msm=sat,horizons=[2],reference=None),
 "ipsi":ipsi,
 "one":lambda:seeded(law(408011,p=(1.,),q=(.2,))),
 "single":lambda:seeded(law(408012,share=1.)),
 "empty":lambda:seeded(law(408013,p=(1.,1.))),
 "gformula":lambda:L.ParametricGFormula(one,reference="ctl",horizons=[1,2],random_state=408004).fit(ds,outcome=o,treatment="A",baseline=["W"]),
 "stochastic":lambda:seeded(d,regimens={"rule":Stochastic(lambda h:(np.asarray(h["W"])[:,None]==np.arange(2)).astype(float),"rule",density_kind="known"),"ctl":0}),
 "linearized":lambda:repl("linearized"),"refit":lambda:repl("refit"),
 "jack":lambda:seeded(dw,id="cl",cluster_variance="jackknife",outcome_learner=LogisticRegression(random_state=408016),competing_learner=LogisticRegression(random_state=408015)), "boot":lambda:seeded(d,n_bootstrap=40),
}
if __name__=="__main__":
 for name in sys.argv[1:] or cases:
    t=process_time()
    try:
        r=cases[name]()
        k=max(r.config.horizons)
        def check():
            if name=="msm": return [r.contrast(lambda x:float(x.sum()),[key for key in r.estimates if "risk" in key])]
            return [total(r,k=k),r.rmst("rule",k+1),r.rmst("rule",k+1,versus="ctl"),r.contrast(lambda x:float(x.sum()),[f"ate_regimen[rule vs ctl, {c} @ t={k}]" for c in "PQ"])]
        with proto.setting("off"): a=check()
        with proto.setting("old"): b=check()
        c=check()
        print(name,line(a[0]),"off old new",*["".join("+" if e.supplies_inference else "-" for e in group) for group in (a,b,c)],c[0].inference,round(process_time()-t,3),flush=True)
        assert all(x.psi==y.psi and x.variance==y.variance for x,y in zip(a,c))
        if name!="msm":
            row=r.incidence_total().query("regimen=='rule'").iloc[-1]
            print(" table",row.to_dict(),"boot",getattr(c[0].bootstrap,"withheld",None),flush=True)
    except Exception as e:
        print(name,type(e).__name__,str(e)[:240],flush=True)
