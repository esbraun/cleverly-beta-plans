"""Likelihood check at slack 1e-11. (1) floor .0005: is a converged fit unchanged by the check? (2) a common event under the floor of a cause 20 times rarer."""
import sys; from haz import *; from sklearn.tree import DecisionTreeClassifier; import cleverly.longitudinal.hazard as hm
raw=hm._secant_step; import guard; chk=hm._secant_step
F=[None]; old=hm.HazardInputs.bounds
hm.HazardInputs.bounds=property(lambda s: old.fget(s) if F[0] is None else (float(np.log(F[0]/(1-F[0]))),float(np.log(.9995/.0005))))
c,n,a,b=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
for s in range(a,b):
    d=draw(n,c,s); Y=d[[f"Y{t}" for t in range(1,T+1)]].to_numpy(); E_=Y[:,-1].sum()/20; m=E_/(n+(1-Y[:,:-1]).sum()); o=[]
    for st,fl in ((raw,None),(chk,None),(chk,min(5e-4,m/(np.sqrt(E_)*max(1,np.log(E_)))))):
        F[0]=fl; hm._secant_step=st
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r=LTMLE({"t":1,"c":0},reference="c",horizons=[T],survival_model="hazard",targeting="iterative",n_folds=2,random_state=0,outcome_learner=DecisionTreeClassifier(random_state=0),treatment_learner=G(False),simultaneous=False).fit(d,outcome=[f"Y{t}" for t in range(1,T+1)],treatment="A",baseline=["W"])
        o+=[r.estimates[f"risk_regimen[{k} @ t={T}]"].psi for k in "tc"]+[float([x.hazard for x in r.fits.values()][0].converged)]
    print(s,*o,flush=True)
