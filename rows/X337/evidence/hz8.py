"""Runaway rate of the hazard walk under the asymmetric rule (floor lowered, ceiling kept at .9995)."""
import sys; from haz import *; from sklearn.neighbors import KNeighborsClassifier; from sklearn.tree import DecisionTreeClassifier
import cleverly.longitudinal.hazard as hm, guard
lr,c,n,a,b,tg=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
F=[None]; old=hm.HazardInputs.bounds
hm.HazardInputs.bounds=property(lambda self: old.fget(self) if F[0] is None else (float(np.log(F[0]/(1-F[0]))),float(np.log(.9995/.0005))))
mk={"knn1":lambda:KNeighborsClassifier(1),"tree":lambda:DecisionTreeClassifier(random_state=0)}[lr]
for s in range(a,b):
    d=draw(n,c,s); Y=d[[f"Y{t}" for t in range(1,T+1)]].to_numpy(); m=Y[:,-1].sum()/(n+(1-Y[:,:-1]).sum()); E_=Y[:,-1].sum(); o=[]
    for fl in (None,min(5e-4,m/(np.sqrt(E_)*max(1,np.log(E_))))):
        F[0]=fl
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r=LTMLE({"t":1,"c":0},reference="c",horizons=[T],survival_model="hazard",targeting=tg,n_folds=2,random_state=0,outcome_learner=mk(),treatment_learner=G(False),simultaneous=False).fit(d,outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W"])
        o+=[r.estimates[f"risk_regimen[{k} @ t={T}]"].psi for k in "tc"]+[float([x.hazard for x in r.fits.values()][0].converged)]
    print(lr,c,n,s,*o,flush=True)
