"""The rounding limit of 6ff98ba7: the same model with a covariate in other units must give the same verdict."""
from common import *
from cleverly.msm import MSM
def model(s,power):
    def design(label,h,w):
        x=np.asarray(w["W"],float); z=np.full(len(x),float(label=="late")); return np.column_stack([np.ones(len(x)),z,x,z*x**power])
    return MSM(design=design,terms=("one","z","W","z:Wp"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known",link="identity")
rng=np.random.default_rng(3); n=1000; base=rng.lognormal(0,.4,n)
f0=table({(0,0):500,(1,0):250,(1,1):250},seed=5)
def pl(name,late): return DynamicRegimen(name,(drawn(lambda h:share_of(.5,h),"a"),drawn(lambda h:share_of(np.where(np.asarray(h["A1"])==1,.5,late),h),"b")))
for power in (1,2,3):
    for s in (1.,1e2,1e4,1e5,1e6,1e7):
        f=f0.assign(W=base*s)
        try:
            r=quiet(lambda:LTMLE({"late":pl("late",.3),"not":pl("not",0.)},msm=model(s,power),**settings(**(ITERATED|dict(treatment_learner=DummyClassifier(),outcome_learner=DummyClassifier())))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"]))
            print(power,f"{s:.0e}",[(e.name[12:-1],None if e.unseen is None else round(e.unseen.shift/e.plugin_std_error,3),"withheld" if e.inference==UNSEEN else "shown") for e in r.estimates.values()])
        except Exception as x: print(power,f"{s:.0e}",type(x).__name__,str(x)[:110])
