"""Identical targets and an exact stress test of the reach. One numerical thread."""
from laws import setup
from run import np,msm,omission_error,replace
from cleverly.longitudinal import LTMLE, SDR
from cleverly.msm import MSM
from cleverly.inference.influence import omitted_ratio,omission_reach,bound_hides
from cleverly.inference.cluster import influence_variance
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal.estimator import _refit_bound,_fitted_replay_matches

def design(l,h,w):
    return np.column_stack([np.ones(len(w)),np.full(len(w),float(str(l)=="always"))])

def compare():
    a=setup("msmr.py","strat l 1 .08 -.15 .8 16000")
    rng=np.random.default_rng(83)
    d=a["law"](6000,rng)
    d["w"]=rng.uniform(.3,1.7,len(d))
    d.loc[::17,"w"]=0
    d["id"]=np.arange(len(d))%60
    for engine,folds in ((LTMLE,1),(LTMLE,2),(SDR,2)):
        opts=dict(outcome_learner=a["C"](),treatment_learner=a["C"](),pseudo_learner=a["R"](),
                  n_folds=folds,simultaneous=False,g_bounds=(.12,1.),random_state=1)
        kw=dict(treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]],outcome="Y",weights="w",id="id")
        g=engine(a["P"],reference="never",**opts).fit(d,**kw)
        f=engine(a["P"],msm=MSM(design=design,terms=("1","diff"),design_kind="known"),reference=None,**opts).fit(d,**kw)
        v=msm(f,".12",{"diff":0})["diff"]
        e=g["ate_regimen[always vs never]"]
        print(engine.__name__,folds,"coefficient",v["psi"],v["R"],v["H"],"contrast",e.psi,e.bound_ratio,e.omission_reach)
        m=f.msm_fits[0]
        D=m.influence_curves[:,1]
        c0,c1=m.fits
        delta=c1.influence_curve_scaled-c0.influence_curve_scaled
        O=c1.omitted_curve_scaled-c0.omitted_curve_scaled
        print("same cells max D gap",max(abs(D-delta)),"R",omitted_ratio(delta,O,f.data.cluster,f.data.weights))
        print("replay",_fitted_replay_matches(f,f.repeats[0],_refit_bound(f,f.repeats[0],(.12,1.))))
        print("roundtrip",loads(dumps(f))["msm_regimen[diff]"].psi)
def synthetic():
    for H in (.649999,.65):
        for R in (.949999,.95):
            print("boundary",R,H,bound_hides(R,H))
    rng=np.random.default_rng(338)
    w=np.repeat([0.,1.,2.,.5,1.5],8)
    cluster=np.repeat(np.arange(5),8)
    for i in range(5000):
        D=rng.normal(size=len(w))*w
        O=rng.normal(size=len(w))*w*.35
        r=omitted_ratio(D,O,cluster,w)
        alt=omitted_ratio(D,O,cluster)
        iid=omitted_ratio(D,O)
        if r<.95 and min(iid,alt)>.95:
            print("centred/unweighted/iid",i,r,alt,iid,omission_reach(1,D,cluster,w))
            break
    print("raw zero",omitted_ratio(D,np.where(w>1,np.inf,0),cluster,w))
if __name__=="__main__":
    synthetic()
    compare()
