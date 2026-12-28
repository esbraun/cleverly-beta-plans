"""Every reported number and status, as text, to compare two checkouts. Fits with and without an empty history."""
import hashlib
from common import *
def dump(tag,r):
    for e in r.estimates.values():
        try: ci=tuple(x.hex() for x in e.ci)
        except Exception as x: ci=type(x).__name__
        h=hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest()[:12]
        print(tag,e.name,float(e.psi).hex(),float(e.plugin_std_error).hex(),h,e.inference,e.support.label,ci,None if e.unseen is None else e.unseen.shift)
for nm,o in MODELS.items():
    dump(nm,late_fit({"late":late_plan(),"never":0},reference="never",horizons=[1,2,3],**o))
    dump(nm+" full",late_fit({"late":late_plan(),"never":0},late_start(1000,start=.15),reference="never",horizons=[1,2,3],**o))
dump("folds",late_fit({"late":late_plan(),"never":0},reference="never",horizons=[1,3],n_folds=3,repeats=2))
dump("sdr trim",late_fit({"late":late_plan(),"never":0},reference="never",horizons=[3],n_folds=3,estimator=SDR,ratio_trim=.95))
fr=late_start(1000); fr["id"]=np.arange(1000)%50; fr["wt"]=1+np.arange(1000)%3
dump("clusters",late_fit({"late":late_plan(),"never":0},fr,reference="never",horizons=[1,3],id="id",weights="wt"))
f=table({(0,0):2000,(1,0):880,(1,1):120},seed=2)
for v in ("influence_curve","policy_weighted"):
    dump(v,quiet(lambda:LTMLE({"q":DynamicRegimen("q",(drawn(lambda h:share_of(.5,h),"a"),drawn(lambda h:share_of(.03,h),"b"))),"both":1},reference="both",variance=v,**settings(**(ITERATED|{"treatment_learner":DummyClassifier()}))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"])))
